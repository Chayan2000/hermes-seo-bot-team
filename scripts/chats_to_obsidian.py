#!/usr/bin/env python3
"""Save every Hermes chat as a Markdown note in an Obsidian vault, one folder per project.

    <vault>/Chats/<Project>/<date> <title> (<short id>).md

Reads the Hermes databases read-only and only rewrites notes whose chat changed, so it is
cheap to run every few minutes. It is silent when all is well: meant for
`hermes cron create "every 5m" --no-agent --script chats_to_obsidian.py --deliver local`.

Which project a chat belongs to, first match wins:
  1. "sessions" in the config: a chat id (or its first characters) -> project
  2. the project the chat is filed under in the Hermes app
  3. a project name, or a "projects" keyword from the config, found in the title or else in the
     first user messages
  4. one-off command-line runs -> "_System", anything else -> "_No project"

Optional config, <hermes home>/chats_to_obsidian.json:
  {"projects": {"Example Ltd": {"match": ["example.com"], "folders": ["Clients/Example"]}},
   "sessions": {"local-1a2b3c4d": "Example Ltd"},
   "extra_dbs": ["D:/old-hermes/state.db"]}

Tool results and model reasoning are left out. Notes are never deleted.
"""
import collections
import hashlib
import json
import os
import re
import shutil
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

RENDER_VERSION = 2  # raise it to rewrite every note after changing the layout
NO_PROJECT, SYSTEM = "_No project", "_System"
FAIL_NOTE = "BACKUP PROBLEM.md"
MAX_ATTACHMENT = 25_000_000
NEEDED = {
    "sessions": {"id", "source", "title", "started_at", "project_id", "model"},
    "messages": {"id", "session_id", "role", "content", "tool_calls", "timestamp",
                 "_compressed_summary", "display_kind", "display_order"},
}
SECRETS = [re.compile(p) for p in (
    r"AIza[\w-]{30,}", r"\bsk-[\w-]{20,}", r"nvapi-[\w-]{20,}", r"\bgh[pousr]_\w{20,}",
    r"\bgithub_pat_\w{20,}", r"\bxox[abprs]-[\w-]{10,}", r"GOCSPX-[\w-]+", r"\bya29\.[\w-]{20,}",
    r"\beyJ[\w-]{15,}\.[\w-]{10,}(?:\.[\w-]+)?", r"\b\d{8,10}:[\w-]{35}\b", r"\bAKIA[A-Z0-9]{16}\b",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)",
)]
NAMED_SECRET = re.compile(
    r"(?i)\b((?:app[ _-]?)?password|passwd|pwd|api[_-]?key|client[_-]?secret|access[_-]?token"
    r"|refresh[_-]?token|authorization)(\\?[\"']?\s*(?:[:=]|\bis\b)\s*\\?[\"']?)((?:bearer |basic )?[^\s\"'\\,}]{6,})")
# Text Hermes puts in the user's place; shown as a system note, not as something they typed.
HARNESS = re.compile(
    r"\[(?:ASYNC DELEGATION|IMPORTANT: (?:Background|\d+ background)|System(?: note)?:|STILL IN PROGRESS"
    r"|Your active task list)|Cronjob Response:")
SUMMARY = re.compile(r"\[(?:CONTEXT COMPACTION|PRIOR CONTEXT)")
ATTACHED = re.compile(r"[A-Za-z]:\\[^\]\n\"'<>|?*]*?native-inputs\\[^\]\n\"'<>|?*]+?\.\w{2,5}(?=[\]\s\"']|$)")


def ro(path):
    con = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True, timeout=20)
    con.row_factory = sqlite3.Row
    return con


def redact(text):
    for pat in SECRETS:
        text = pat.sub("[secret removed]", text)
    return NAMED_SECRET.sub(r"\1\2[secret removed]", text)


def plain(content):
    """Message content as text; multimodal messages are stored as '\\x00json:[parts]'."""
    if content is None:
        return ""
    if isinstance(content, bytes):
        content = content.decode("utf-8", "replace")
    if content.startswith("\x00json:"):
        try:
            parts = json.loads(content[6:])
            content = "\n".join(p.get("text") or f"[{p.get('type', 'attachment')}]" if isinstance(p, dict)
                                else str(p) for p in (parts if isinstance(parts, list) else [parts]))
        except ValueError:
            pass
    return content.replace("\x00", "")


def safe_name(name, limit=70):
    name = re.sub(r'[<>:"/\\|?*#^\[\]\x00-\x1f\ufffd]', " ", name or "")
    name = re.sub(r"\s+", " ", name)[:limit].strip(" .")
    if re.fullmatch(r"(?i)con|prn|aux|nul|com\d|lpt\d", name):
        name += "_"
    return name or "Untitled chat"


def link(name):
    """Show pictures and videos in the note; link to documents."""
    media = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".mp4", ".webm", ".mov")
    return f"{'!' if name.endswith(media) else ''}[[{name}]]"


def stamp(ts, fmt="%d %b %Y %H:%M"):
    return datetime.fromtimestamp(ts).strftime(fmt)


def write_text(path, text):
    """Write only when the content differs, and never leave a half-written note."""
    data = text.encode("utf-8", "replace")
    if path.exists() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name[:40] + ".tmp")
    tmp.write_bytes(data)
    for attempt in range(5):  # Obsidian or a sync client can hold the file for a moment
        try:
            os.replace(tmp, path)
            return True
        except PermissionError:
            if attempt == 4:
                tmp.unlink(missing_ok=True)
                raise
            time.sleep(0.3)


class Exporter:
    def __init__(self, home, vault):
        self.home, self.vault = Path(home), Path(vault)
        self.root = self.vault / "Chats"
        cfg_path = self.home / "chats_to_obsidian.json"
        cfg = json.loads(cfg_path.read_text("utf-8-sig")) if cfg_path.exists() else {}
        self.projects = cfg.get("projects", {})
        self.overrides = cfg.get("sessions", {})
        self.extra_dbs = cfg.get("extra_dbs", [])
        self.state_path = self.home / "state" / "chats_to_obsidian.json"
        self.state = json.loads(self.state_path.read_text("utf-8")) if self.state_path.exists() else {}
        self.app_projects = {}
        self.written = 0
        self.problems = []

    # -- which project --------------------------------------------------------------------
    def load_app_projects(self):
        for db in [self.home / "projects.db", *sorted(self.home.glob("profiles/*/projects.db"))]:
            if db.exists():
                con = ro(db)
                for row in con.execute("select id, name from projects"):
                    self.app_projects.setdefault(row["id"], row["name"])
                con.close()

    def project_for(self, chat_id, project_id, title, first_texts, source):
        for prefix, name in self.overrides.items():
            if chat_id.startswith(prefix):
                return name
        if project_id in self.app_projects:
            return self.app_projects[project_id]
        if source == "oneshot":
            return SYSTEM
        for text in [title or "", *first_texts]:
            for name in [*self.projects, *self.app_projects.values()]:
                keys = [name, *self.projects.get(name, {}).get("match", [])]
                if any(k.lower() in text.lower() for k in keys):
                    return name
        return NO_PROJECT

    # -- writing --------------------------------------------------------------------------
    def attach(self, src, folder, name=None):
        src = Path(src)
        try:
            if not src.is_file() or src.stat().st_size > MAX_ATTACHMENT:
                return None
            digest = hashlib.sha256(src.read_bytes()).hexdigest()[:10]
            name = Path(name or src.name)
            target = folder / "attachments" / f"{digest}-{safe_name(name.stem, 40)}{name.suffix.lower()}"
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, target)
            return target.name
        except OSError:
            return None

    def body(self, text, folder, old):
        """Redact a message and put copies of its attached files in the vault."""
        links = []
        for path in dict.fromkeys(ATTACHED.findall(text)):
            # Hermes prunes its cache, so remember what was already copied.
            name = old.get(path) or self.attach(path, folder)
            if name:
                old[path] = name
                links.append(link(name))
        return redact(text).strip() + ("\n\n" + "\n".join(links) if links else "")

    def save(self, key, sig, title, project, started, meta, render):
        """Write one chat note if its chat, title or project changed since the last run."""
        old = self.state.get(key, {})
        folder = self.root / safe_name(project)
        short = hashlib.sha1(key.encode()).hexdigest()[:6]
        path = folder / f"{stamp(started, '%Y-%m-%d')} {safe_name(title)} ({short}).md"
        rel = path.relative_to(self.vault).as_posix()
        current = self.vault / old["path"] if old.get("path") else None
        if current and not current.exists():  # moved by hand inside Chats: follow it
            found = [p for p in self.root.rglob(f"*({short}).md")]
            current = found[0] if found else None
        if current and old.get("target") == rel:
            path = current  # title and project unchanged: keep it wherever the user put it
            folder = path.parent
        if old.get("sig") == sig and current and old.get("target") == rel:
            old["path"] = path.relative_to(self.vault).as_posix()
            return
        files = old.get("files", {})
        text, count = render(folder, files)
        if not count:
            return
        head = ["---", f"title: {json.dumps(redact(title), ensure_ascii=False)}",
                f"project: {json.dumps(project, ensure_ascii=False)}",
                *(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items()),
                f"started: {stamp(started, '%Y-%m-%dT%H:%M')}", f"messages: {count}", "---", "",
                f"# {redact(title)}", ""]
        self.written += write_text(path, "\n".join(head) + text)
        if current and current != path and current.exists():
            current.unlink()  # our own note, now saved under its new title or project
        self.state[key] = {"sig": sig, "path": path.relative_to(self.vault).as_posix(), "target": rel,
                           "title": title, "project": project, "started": started, "files": files,
                           "count": count, "bot": meta.get("bot", "")}

    # -- one-to-one chats -----------------------------------------------------------------
    def export_db(self, db, profile):
        con = ro(db)
        try:
            for table, need in NEEDED.items():
                missing = need - {r[1] for r in con.execute(f"pragma table_info({table})")}
                if missing:
                    raise RuntimeError(f"{table} has no {', '.join(sorted(missing))}; Hermes changed its database")
            sigs = {r[0]: f"{r[1]}-{r[2]}-{r[3]}" for r in con.execute(
                "select session_id, count(*), max(id), sum(length(content)) from messages "
                "where role in ('user','assistant') group by session_id")}
            for s in con.execute("select * from sessions where source != 'subagent' order by started_at").fetchall():
                if s["id"] not in sigs:
                    continue  # opened but never used
                if s["source"] == "bot_room" and self.in_room_log(con, s):
                    continue
                try:
                    self.export_session(con, s, profile, sigs[s["id"]])
                except (OSError, ValueError) as err:
                    self.problems.append(f"{profile} chat {s['id'][:14]}: {type(err).__name__}")
        finally:
            con.close()

    def in_room_log(self, con, s):
        """Group chats are exported once from the room log, not once per bot."""
        if any(room in (s["title"] or "") for room in self.rooms):
            return True
        for (text,) in con.execute("select content from messages where session_id=? and role='assistant' "
                                   "and length(content)>40", (s["id"],)):
            if self.squash(plain(text)) in self.room_texts:
                return True
        first = con.execute("select content from messages where session_id=? and role='user' order by id limit 1",
                            (s["id"],)).fetchone()
        name = re.match(r'\[Discussion: "(.+?)"\]', plain(first[0])) if first else None
        return bool(name and name.group(1) in self.rooms.values())

    @staticmethod
    def squash(text):
        return re.sub(r"\W+", "", text)[:80]

    def export_session(self, con, s, profile, sig):
        firsts = [plain(r[0]) for r in con.execute(
            "select content from messages where session_id=? and role='user' and "
            "coalesce(_compressed_summary,0)=0 order by id limit 3", (s["id"],))]
        filed = s["project_id"] if "project_id" in s.keys() else None  # older backups lack it
        project = self.project_for(s["id"], filed, s["title"], firsts, s["source"])
        title = s["title"] or ""
        if title == "Bot Chat":  # every bot has one, so say whose it is
            title = f"Bot Chat with {profile}"
        if not title:
            first = next((t for t in firsts if not HARNESS.match(t)), "")
            first = re.sub(r"@(?:file|url):(?:`[^`]*`|\S+)|\[[^\]]*\]", " ", first)
            title = safe_name(first, 60) if first.strip() else "Untitled chat"

        def render(folder, files):
            out, tools, seen, count = [], [], set(), 0

            def flush():
                if tools:
                    out.append(f"> [!note]- Steps taken ({len(tools)})\n" + "\n".join(f"> - {t}" for t in tools) + "\n")
                    tools.clear()
            for m in con.execute("select * from messages where session_id=? and role in ('user','assistant') "
                                 "order by display_order, id", (s["id"],)):
                text = plain(m["content"])
                if m["_compressed_summary"] or m["display_kind"] == "hidden" or SUMMARY.match(text):
                    continue
                # When Hermes compresses a long chat it stores the latest messages again, same uid.
                uid = m["message_uid"] if "message_uid" in m.keys() else None
                key = uid or (m["role"], text, m["timestamp"], m["tool_calls"])
                if key in seen:
                    continue
                seen.add(key)
                if text.strip():
                    flush()
                    count += 1
                    content, when = self.body(text, folder, files), stamp(m["timestamp"], "%d %b %H:%M")
                    if m["role"] == "user" and HARNESS.match(text):
                        out.append(f"> [!info]- System message · {when}\n"
                                   + "\n".join("> " + x for x in content.splitlines()) + "\n")
                    else:
                        out.append(f"### {'You' if m['role'] == 'user' else profile} · {when}\n\n{content}\n")
                tools.extend(self.tool_lines(m["tool_calls"]))
            flush()
            return "\n".join(out), count

        self.save(f"{profile}:{s['id']}", f"{RENDER_VERSION}-{sig}", title, project, s["started_at"],
                  {"bot": profile, "model": s["model"] or "", "chat_id": s["id"]}, render)

    @staticmethod
    def tool_lines(raw):
        try:
            calls = json.loads(raw) if raw else []
        except ValueError:
            return []
        lines = []
        for call in calls if isinstance(calls, list) else []:
            fn = call.get("function") or {}
            args = fn.get("arguments") or ""
            args = args if isinstance(args, str) else json.dumps(args, ensure_ascii=False)
            # Redact before cutting, or half a key could survive the cut.
            args = re.sub(r"\s+", " ", redact(args).replace("`", "'"))
            lines.append(f"**{fn.get('name', 'tool')}** `{args[:140]}{'…' if len(args) > 140 else ''}`")
        return lines

    # -- group chats ----------------------------------------------------------------------
    def load_rooms(self, con):
        self.rooms, self.room_texts = {}, set()
        if not con.execute("select 1 from sqlite_master where name='hosted_room_events'").fetchone():
            return
        self.rooms = {r["room_id"]: r["name"] for r in con.execute(
            "select room_id, name from hosted_rooms where room_id in "
            "(select room_id from hosted_room_events where kind='message.user')")}
        for (raw,) in con.execute("select payload_json from hosted_room_events where kind='message.member'"):
            text = json.loads(raw).get("text") or ""
            if len(text) > 40:
                self.room_texts.add(self.squash(text))

    def export_rooms(self, con):
        for room, name in self.rooms.items():
            count, last, started = con.execute(
                "select count(*), max(seq), min(created_at) from hosted_room_events "
                "where room_id=? and kind like 'message.%'", (room,)).fetchone()
            firsts = [json.loads(r[0]).get("text") or "" for r in con.execute(
                "select payload_json from hosted_room_events where room_id=? and kind='message.user' "
                "order by seq limit 3", (room,))]

            def render(folder, files, room=room):
                out = []
                blobs = {r[0]: r[1] for r in con.execute(
                    "select attachment_id, blob_id from hosted_room_attachments where room_id=?", (room,))}
                for e in con.execute("select * from hosted_room_events where room_id=? and kind in "
                                     "('message.user','message.member') order by seq", (room,)):
                    data, actor = json.loads(e["payload_json"]), json.loads(e["actor_json"])
                    who = "You" if e["kind"] == "message.user" else actor.get("profile") or actor.get("id", "bot")
                    text = self.body(data.get("text") or "", folder, files)
                    for a in data.get("attachments") or []:
                        aid = a.get("attachment_id")
                        src = self.home / "hosted-room-attachments" / "blobs" / str(blobs.get(aid))
                        kept = files.get(aid) or self.attach(src, folder, a.get("name") or "file")
                        if kept:
                            files[aid] = kept
                        text += f"\n\n{link(kept)}" if kept else f"\n\n[attachment no longer available: {a.get('name')}]"
                    out.append(f"### {who} · {stamp(e['created_at'], '%d %b %H:%M')}\n\n{text}\n")
                return "\n".join(out), len(out)

            self.save(f"room:{room}", f"{RENDER_VERSION}-{count}-{last}", name,
                      self.project_for(room, None, name, firsts, "room"), started,
                      {"bot": "group chat", "chat_id": room}, render)

    # -- index notes ----------------------------------------------------------------------
    def write_indexes(self):
        groups = collections.defaultdict(list)
        for entry in self.state.values():
            groups[entry["project"]].append(entry)
        home = ["# Chats", "", "All Hermes chats, sorted by project. These notes are written automatically and are "
                "overwritten when a chat continues, so keep your own notes in other files.", ""]
        for project in sorted(groups, key=lambda p: (p.startswith("_"), p.lower())):
            chats = sorted(groups[project], key=lambda e: -e["started"])
            index = f"{safe_name(project)} - All chats"
            home.append(f"- [[{index}|{project}]]: {len(chats)} chat{'s' if len(chats) != 1 else ''}")
            page = [f"# {project}", ""]
            folders = [f for f in self.projects.get(project, {}).get("folders", []) if (self.vault / f).exists()]
            if folders:
                page += ["## Work files", ""]
                page += [f"- [{f}](<{(self.vault / f).as_uri().replace('%20', ' ')}>)" for f in folders] + [""]
            page += ["## Chats", ""]
            page += [f"- {stamp(e['started'], '%d %b %Y')} · [[{Path(e['path']).stem}|"
                     f"{safe_name(redact(e['title']), 90)}]] · {e['bot']}, {e['count']} messages" for e in chats]
            self.written += write_text(self.root / safe_name(project) / f"{index}.md", "\n".join(page) + "\n")
        self.written += write_text(self.root / "Chats Home.md", "\n".join(home) + "\n")

    def run(self):
        self.load_app_projects()
        main = ro(self.home / "state.db")
        try:
            self.load_rooms(main)
            self.export_rooms(main)
        finally:
            main.close()
        dbs = [(self.home / "state.db", "hermes")]
        dbs += [(p, p.parent.name) for p in sorted(self.home.glob("profiles/*/state.db"))]
        live = set()
        for db, _ in dbs:
            con = ro(db)
            live |= {r[0] for r in con.execute("select id from sessions")}
            con.close()
        for db, profile in dbs:
            try:
                self.export_db(db, profile)
            except (sqlite3.Error, RuntimeError) as err:
                self.problems.append(f"{profile}: {err}")
        for db in self.extra_dbs:  # old backups: only chats that no longer exist in Hermes
            if Path(db).exists() and f"extra:{db}" not in self.state_done():
                self.export_extra(db, live)
        self.write_indexes()

    def state_done(self):
        return {f"extra:{e['extra']}" for e in self.state.values() if e.get("extra")}

    def export_extra(self, db, live):
        con = ro(db)
        try:
            sigs = {r[0]: f"{r[1]}-{r[2]}" for r in con.execute(
                "select session_id, count(*), max(id) from messages where role in ('user','assistant') group by 1")}
            for s in con.execute("select * from sessions where source not in ('subagent','bot_room')").fetchall():
                if s["id"] in sigs and s["id"] not in live:
                    self.export_session(con, s, "hermes", sigs[s["id"]])
                    if f"hermes:{s['id']}" in self.state:
                        self.state[f"hermes:{s['id']}"]["extra"] = str(db)
        finally:
            con.close()

    def save_state(self):
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        write_text(self.state_path, json.dumps(self.state, ensure_ascii=False, indent=1))


def find_vault(home):
    if os.environ.get("OBSIDIAN_VAULT_PATH"):
        return os.environ["OBSIDIAN_VAULT_PATH"]
    env = Path(home) / ".env"
    for line in env.read_text("utf-8-sig").splitlines() if env.exists() else []:
        if line.startswith("OBSIDIAN_VAULT_PATH="):
            return line.split("=", 1)[1].strip().strip("\"'")
    return ""


def main():
    home = Path(os.environ.get("HERMES_HOME") or Path(__file__).resolve().parent.parent)
    if home.parent.name == "profiles":
        home = home.parent.parent
    vault = find_vault(home)
    if not vault or not Path(vault).is_dir():
        print("Chat backup did not run: OBSIDIAN_VAULT_PATH is not set or the folder is missing.")
        return 1
    lock = home / "state" / "chats_to_obsidian.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        if lock.exists() and time.time() - lock.stat().st_mtime > 900:
            lock.unlink()  # left behind by a run that was killed
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        return 0  # another run is busy
    alert = Path(vault) / "Chats" / FAIL_NOTE
    try:
        exporter = Exporter(home, vault)
        try:
            exporter.run()
        finally:
            exporter.save_state()
        problems = exporter.problems
        if "--verbose" in sys.argv:
            print(f"{len(exporter.state)} chats saved, {exporter.written} files written")
    except Exception as err:  # noqa: BLE001 - any failure must be visible in the vault
        problems = [f"{type(err).__name__}: {err}"]
    finally:
        lock.unlink(missing_ok=True)
    if problems:
        text = "# Chat backup problem\n\nSome chats are not being saved:\n\n" + "\n".join(f"- {p}" for p in problems) + "\n"
        write_text(alert, redact(text))
        print(redact(text).encode("ascii", "replace").decode())
        return 1
    alert.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
