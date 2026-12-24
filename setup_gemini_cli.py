#!/usr/bin/env python3
"""Install seo-pilot into Google Gemini CLI as an extension.

Run from anywhere:  python setup_gemini_cli.py [options]

Google moved personal accounts (free, AI Pro, AI Ultra) from Gemini CLI to Antigravity
on 18 June 2026. With one of those, use setup_antigravity.py instead: Antigravity's
`agy` command line runs the same plugin. This installer is for Gemini CLI with an API
key, Vertex AI or a Code Assist licence.

Builds one self-contained extension in ~/.gemini/seo-pilot-extension/, then installs it
with `gemini extensions install`. Gemini CLI skips extensions that are only copied into
~/.gemini/extensions/. The extension holds:
  gemini-extension.json    name, description and the Google Search Console / GA4 MCP
                           server, if google_search_analytics_mcp is installed
  skills/                  every skill in skills/seo/
  commands/seo-pilot.toml  the /seo-pilot command: seo-pilot's system prompt from
                           profiles/seo-pilot/config.yaml with a short Gemini CLI
                           adapter. It only runs when you type /seo-pilot.

Gemini CLI asks you to trust the build folder and to confirm the extension's skills and
MCP server: answer y. This script never edits ~/.gemini/settings.json. Re-run
after changing the skills or seo-pilot's prompt in this repo. The installed extension is
copied to ~/.gemini/extensions-backup/<UTC stamp>/ first. The Hermes files are only read.

Options:
  --gemini PATH         The gemini program (default: from PATH). Without it, the script
                        builds the extension and prints the install command.
  --python PATH         Python for the gate script and MCP server (default: this one)
  --oauth-client PATH   Google OAuth client_secret.json for the MCP server (default:
                        $GOOGLE_OAUTH_CLIENT_FILE, then the path from the last install)
  --no-mcp              Leave out the MCP server
"""

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import setup_antigravity as plugin  # noqa: E402
import setup_claude_code as shared  # noqa: E402

EXTENSION = "seo-pilot"
# Gemini CLI builds tool names as mcp_<server>_<tool>, so the server name has no underscores.
SERVER = "google-search-analytics"
DESCRIPTION = "Start seo-pilot: a solo SEO analyst with staged approval"

HEADER = """\
# seo-pilot (Gemini CLI)

## First reply: do this before anything else

1. Activate the seo-pilot-workflow skill with the activate_skill tool and read it. Do not answer from memory or from this text alone. If that fails, tell the user it failed and stop.
2. Pick the matching workflow template there and reply with: the numbered stage plan, the working folder (inside the projects home if one is set; otherwise suggest an absolute one for the user to confirm, never assume the current folder), and anything you need from them.
3. End your turn. Create no files and start no stage until the user approves the plan and the folder. Missing page content or Search Console access is not a reason to skip the plan: say which stage it affects.

Before each later stage, activate that stage's skill the same way.

## Running in Gemini CLI, not Hermes

For the rest of this session you are seo-pilot, as described below. Where the text below and the skills were written for Hermes:
- **Skills**: "load skill X" or `skill_view(name="X")` means activate the X skill with activate_skill. Your skills: {names}.
- **Search Console / GA4**: search_console_sites, search_console_query and the other Google tools come from the `{server}` MCP server. If they are missing, the server is not connected: say so, mark the data as blocked, and tell the user to run `python setup_gemini_cli.py` from the hermes-seo-bot-team repo, then restart Gemini CLI.
- **Web search**: where the rules say web_search, use google_web_search and web_fetch. google_web_search gives a summary, not rank positions: never report a Google ranking from it. Use GSC for Google positions.
- **The chat** is this session. After each stage, give the short plain-text summary and end your turn; start the next stage only after the user says go. Do not hand stages to subagents.
- **Files**: write only inside the agreed working folder. If it is outside the current workspace, ask the user to add it with `/directory add <folder>`; do not save somewhere else. For website changes the user asks for, follow the "Website edits and other actions" rules; never edit a site's code, CMS or settings otherwise, even if the files are on this machine.
- **Gate commands**: in PowerShell, put `&` before the quoted Python path.

"""


def build_command(python, skills_dir):
    """Return commands/seo-pilot.toml."""
    header = HEADER.format(names=", ".join(shared.repo_skills()), server=SERVER)
    prompt = shared.build_pilot_skill(shared.PILOT_CONFIG.read_text(encoding="utf-8"),
                                      python, skills_dir, header=header, request="{{args}}")
    # !{...} runs a shell command and @{...} inserts a file; ''' would end the TOML string.
    for bad in ("!{", "@{", "'''"):
        if bad in prompt:
            raise ValueError(f"seo-pilot's prompt contains {bad}, which Gemini CLI would interpret")
    return ("# Generated by setup_gemini_cli.py in the hermes-seo-bot-team repo; changes here are overwritten.\n"
            f'description = "{DESCRIPTION}"\n' + f"prompt = '''\n{prompt}'''\n")


def previous_oauth_client(ext_dir):
    try:
        cfg = json.loads((ext_dir / "gemini-extension.json").read_text(encoding="utf-8"))
        return cfg["mcpServers"][SERVER]["env"]["GOOGLE_OAUTH_CLIENT_FILE"]
    except (OSError, ValueError, KeyError, TypeError):
        return ""


def build(build_dir, installed_dir, python, server):
    skills_dir = build_dir / "skills"
    # The command names the gate script where Gemini CLI will put it, not in the build folder.
    command = build_command(python, installed_dir / "skills")
    build_dir.mkdir(parents=True, exist_ok=True)
    plugin.clear(build_dir)
    skills_dir.mkdir()
    for name in shared.repo_skills():
        shared.copy_skill(name, skills_dir / name)
        print(f"  {name}")
    (build_dir / "commands").mkdir()
    (build_dir / "commands" / f"{EXTENSION}.toml").write_text(command, encoding="utf-8")
    print("  seo-pilot (the /seo-pilot command)")
    manifest = {"name": EXTENSION, "version": "1.0.0", "description": plugin.MANIFEST["description"]}
    if server:
        manifest["mcpServers"] = {SERVER: server}
    plugin.write_json(build_dir / "gemini-extension.json", manifest)


def register(gemini, build_dir, installed_dir):
    """Install the built extension with Gemini CLI. Returns True if it worked."""
    def run(*args):
        # Shares this terminal, so the user sees and answers Gemini CLI's own questions.
        # Run in the build folder, or Gemini CLI also asks to trust the current folder.
        sys.stdout.flush()
        return subprocess.run([gemini, "extensions", *args], cwd=build_dir)
    if installed_dir.exists():
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        saved = installed_dir.parent.parent / "extensions-backup" / stamp / EXTENSION
        shutil.copytree(installed_dir, saved)
        print(f"  previous extension copied to {saved}")
        run("uninstall", EXTENSION)
    print("  Gemini CLI now asks you to trust the folder and confirm the extension: answer y.\n")
    result = run("install", str(build_dir))
    if result.returncode or not (installed_dir / "gemini-extension.json").is_file():
        print("\n  FAILED: Gemini CLI did not install the extension (see its message above). Re-run this script,\n"
              f'  or run: gemini extensions install "{build_dir}"')
        return False
    print(f"\n  installed in {installed_dir}")
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description="Install seo-pilot into Gemini CLI.")
    ap.add_argument("--gemini", default=shutil.which("gemini") or "")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--oauth-client", default=os.environ.get("GOOGLE_OAUTH_CLIENT_FILE", ""))
    ap.add_argument("--no-mcp", action="store_true")
    args = ap.parse_args(argv)
    args.oauth_client = shared.oauth_path(args.oauth_client)

    # GEMINI_CLI_HOME is Gemini CLI's own way to move its settings folder.
    root = Path(os.environ.get("GEMINI_CLI_HOME") or Path.home()).resolve() / ".gemini"
    build_dir, installed_dir = root / "seo-pilot-extension", root / "extensions" / EXTENSION
    server, note = None, "left out (--no-mcp)"
    if not args.no_mcp:
        check = subprocess.run([args.python, "-c", f"import {shared.MCP_MODULE}"], capture_output=True)
        if check.returncode:
            note = f"left out: {shared.MCP_MODULE} is not installed for {args.python} (bash setup.sh installs it)"
        else:
            oauth = args.oauth_client or previous_oauth_client(build_dir)
            server = plugin.mcp_config(args.python, oauth)["mcpServers"][shared.MCP_NAME]
            note = "included" if oauth else (
                "included, but WARNING: no OAuth client file given (--oauth-client or $GOOGLE_OAUTH_CLIENT_FILE)")

    print(f"=== 1. Build the extension -> {build_dir} ===")
    build(build_dir, installed_dir, args.python, server)
    print(f"  Google Search Console / GA4 MCP server: {note}")
    print("\n=== 2. Install it in Gemini CLI ===")
    if not args.gemini:
        print("  gemini program not found, so the extension is built but NOT installed. Install Gemini CLI\n"
              "  (npm install -g @google/gemini-cli) and re-run this script, or run:\n"
              f'    gemini extensions install "{build_dir}"')
        return 1
    if not register(args.gemini, build_dir, installed_dir):
        return 1
    print("\nDone. Restart Gemini CLI, open your client's folder, and type:"
          "  /seo-pilot example.com full audit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
