import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "chats_to_obsidian.py"


class ChatsToObsidianTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home, self.vault = Path(tmp.name, "hermes"), Path(tmp.name, "vault")
        self.home.mkdir()
        self.vault.mkdir()
        self.con = sqlite3.connect(self.home / "state.db")
        self.addCleanup(self.con.close)
        self.con.executescript("""
            create table sessions(id text, source text, title text, started_at real, project_id text, model text);
            create table messages(id integer primary key, session_id text, role text, content text, tool_calls text,
              timestamp real, _compressed_summary int default 0, display_kind text, display_order int,
              message_uid text);
            create table hosted_rooms(room_id text, name text);
            create table hosted_room_events(room_id text, seq int, kind text, actor_json text, payload_json text,
              created_at real);
            create table hosted_room_attachments(attachment_id text, blob_id text, room_id text);""")
        projects = sqlite3.connect(self.home / "projects.db")
        projects.execute("create table projects(id text, name text)")
        projects.executemany("insert into projects values(?,?)", [("p1", "Acme"), ("p2", "Beta")])
        projects.commit()
        projects.close()
        self.n = 0

    def chat(self, sid, title="A chat", project=None, source="local"):
        self.con.execute("insert into sessions values(?,?,?,?,?,?)", (sid, source, title, 1.8e9, project, "m"))

    def say(self, sid, role, text, calls=None, summary=0, kind=None, ts=None, uid=None):
        self.n += 1
        self.con.execute("insert into messages values(?,?,?,?,?,?,?,?,?,?)", (
            self.n, sid, role, text, json.dumps(calls) if calls else None, ts or 1.8e9 + self.n, summary, kind, self.n, uid))

    def run_it(self, code=0):
        self.con.commit()
        env = {**os.environ, "HERMES_HOME": str(self.home), "OBSIDIAN_VAULT_PATH": str(self.vault)}
        env.pop("PYTHONIOENCODING", None)
        r = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        if code == 0:
            self.assertEqual(r.stdout + r.stderr, "")

    def notes(self, project):
        return [p for p in (self.vault / "Chats" / project).glob("*.md") if "All chats" not in p.name]

    def test_files_chats_by_project(self):
        (self.home / "chats_to_obsidian.json").write_text(json.dumps(
            {"projects": {"Gamma": {"match": ["gamma.com"]}}, "sessions": {"s3": "Picked"}}))
        for sid, project, source in (("s1", "p1", "local"), ("s2", None, "local"), ("s3", None, "local"),
                                     ("s4", None, "local"), ("s5", None, "oneshot"), ("s6", None, "subagent")):
            self.chat(sid, project=project, source=source)
            self.say(sid, "user", "look at https://gamma.com" if sid == "s2" else "hello")
        self.chat("empty")
        self.run_it()
        for folder in ("Acme", "Gamma", "Picked", "_No project", "_System"):
            self.assertEqual(len(self.notes(folder)), 1, folder)

    def test_keeps_compacted_history_without_copies_or_summaries(self):
        self.chat("s1", project="p1")
        self.say("s1", "user", "first \U0001f4ce question", ts=5e8)
        self.say("s1", "user", "first \U0001f4ce question", ts=5e8)
        self.say("s1", "user", "SUMMARY", summary=1)
        self.say("s1", "assistant", "HIDDEN", kind="hidden")
        self.say("s1", "tool", "RAW OUTPUT")
        self.say("s1", "assistant", "the answer")
        self.run_it()
        text = self.notes("Acme")[0].read_text("utf-8")
        self.assertEqual(text.count("first \U0001f4ce question"), 1)
        self.assertIn("the answer", text)
        for hidden in ("SUMMARY", "HIDDEN", "RAW OUTPUT"):
            self.assertNotIn(hidden, text)

    def test_copies_with_a_new_time_are_dropped_but_real_repeats_stay(self):
        self.chat("s1", project="p1")
        self.say("s1", "assistant", "stage finished", uid="a")
        self.say("s1", "user", "go ahead", uid="b")
        self.say("s1", "assistant", "stage finished", uid="a")
        self.say("s1", "user", "go ahead", uid="c")
        self.run_it()
        text = self.notes("Acme")[0].read_text("utf-8")
        self.assertEqual((text.count("stage finished"), text.count("go ahead")), (1, 2))

    def test_removes_secrets(self):
        self.chat("s1", project="p1")
        key = "sk-" + "a1" * 20
        self.say("s1", "user", f"use {key} and password: hunter22x")
        self.say("s1", "assistant", "ok", [{"function": {"name": "terminal", "arguments": json.dumps(
            {"command": "x" * 120 + key, "api_key": "zzzzzzzz9"})}}])
        self.run_it()
        text = self.notes("Acme")[0].read_text("utf-8")
        for secret in (key[:12], "hunter22x", "zzzzzzzz9"):
            self.assertNotIn(secret, text)

    def test_second_run_writes_nothing_and_new_message_updates(self):
        self.chat("s1", project="p1")
        self.say("s1", "user", "one")
        self.run_it()
        before = {p: p.stat().st_mtime_ns for p in self.vault.rglob("*") if p.is_file()}
        self.run_it()
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.vault.rglob("*") if p.is_file()})
        self.say("s1", "assistant", "two")
        self.run_it()
        self.assertIn("two", self.notes("Acme")[0].read_text("utf-8"))

    def test_rename_and_project_change_move_the_note(self):
        self.chat("s1", title='Old: "name"?', project="p1")
        self.say("s1", "user", "one")
        self.run_it()
        self.con.execute("update sessions set title='New name', project_id='p2'")
        self.run_it()
        self.assertEqual(self.notes("Acme"), [])
        self.assertIn("New name", self.notes("Beta")[0].name)

    def test_note_survives_deleted_chat_and_manual_move(self):
        self.chat("s1", project="p1")
        self.say("s1", "user", "one")
        self.run_it()
        note = self.notes("Acme")[0]
        moved = self.vault / "Chats" / "Mine" / note.name
        moved.parent.mkdir()
        note.rename(moved)
        self.say("s1", "assistant", "two")
        self.run_it()
        self.assertEqual(self.notes("Acme"), [])
        self.assertIn("two", moved.read_text("utf-8"))
        self.con.executescript("delete from sessions; delete from messages")
        self.run_it()
        self.assertTrue(moved.exists())

    def test_group_chat_saved_once_with_attachment(self):
        blob = self.home / "hosted-room-attachments" / "blobs" / "b1"
        blob.parent.mkdir(parents=True)
        blob.write_bytes(b"png")
        self.con.execute("insert into hosted_rooms values('room-1','Acme')")
        self.con.execute("insert into hosted_room_attachments values('a1','b1','room-1'), ('a2','b1','room-1')")
        for seq, kind, actor, data in (
                (1, "message.user", {"id": "desktop"}, {"text": "hi team", "attachments": [
                    {"attachment_id": "a1", "name": "shot.png"}, {"attachment_id": "a2", "name": "plan.md"}]}),
                (2, "message.member", {"profile": "writer"}, {"text": "hello from the writer"})):
            self.con.execute("insert into hosted_room_events values('room-1',?,?,?,?,1.8e9)",
                             (seq, kind, json.dumps(actor), json.dumps(data)))
        self.chat("s1", title="Group: room-1", source="bot_room")
        self.say("s1", "assistant", "hello from the writer")
        self.run_it()
        notes = self.notes("Acme")
        self.assertEqual(len(notes), 1)
        text = notes[0].read_text("utf-8")
        self.assertRegex(text, r"!\[\[\w+-shot\.png\]\]")
        self.assertRegex(text, r"(?<!!)\[\[\w+-plan\.md\]\]")

    def test_changed_database_is_reported_then_cleared(self):
        self.chat("s1", project="p1")
        self.say("s1", "user", "one")
        self.con.execute("alter table messages rename column display_order to other")
        self.run_it(code=1)
        self.assertTrue((self.vault / "Chats" / "BACKUP PROBLEM.md").exists())
        self.con.execute("alter table messages rename column other to display_order")
        self.run_it()
        self.assertFalse((self.vault / "Chats" / "BACKUP PROBLEM.md").exists())


if __name__ == "__main__":
    unittest.main()
