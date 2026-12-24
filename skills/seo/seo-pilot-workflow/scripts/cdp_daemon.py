"""Persistent CDP daemon: ONE connection to the user's Chrome (one Allow click), runs job files.

Start it as a background process (Hermes: terminal background=true, notify=true):
  <python with websockets> cdp_daemon.py <workdir>
Then drop Python code into <workdir>/jobs/<name>.py (write .tmp then rename);
the daemon exec()s it with cdp(), ev(), json, time, STATE in scope and writes <name>.out.
Helper: run_job.sh <workdir> <name> [timeout_s] < code

Needs remote debugging switched on in Chrome (chrome://inspect/#remote-debugging) and the
websockets package. Set CHROME_USER_DATA_DIR if Chrome keeps its profiles somewhere unusual.

STATE (e.g. STATE['sid'] from Target.attachToTarget) lives only in this process:
after any restart, run an attach job before anything that reads STATE.
"""
import json, os, sys, time, traceback, io, contextlib, glob
from websockets.sync.client import connect

BASE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(__file__))
JOBS = os.path.join(BASE, "jobs")
os.makedirs(JOBS, exist_ok=True)
# Jobs left over from a killed daemon would run before re-attach (KeyError on STATE): park them.
for jf in glob.glob(os.path.join(JOBS, "*.py")):
    os.replace(jf, jf + ".stale")
try: os.remove(os.path.join(BASE, "ready"))
except FileNotFoundError: pass
def chrome_dir():
    if os.environ.get("CHROME_USER_DATA_DIR"): return os.environ["CHROME_USER_DATA_DIR"]
    if sys.platform == "win32": return os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data")
    if sys.platform == "darwin": return os.path.expanduser("~/Library/Application Support/Google/Chrome")
    return os.path.expanduser("~/.config/google-chrome")

PORTFILE = os.path.join(chrome_dir(), "DevToolsActivePort")
if not os.path.exists(PORTFILE):
    raise SystemExit(f"{PORTFILE} not found: open Chrome and switch on remote debugging at chrome://inspect/#remote-debugging")
port, path = open(PORTFILE).read().split()[:2]
log = open(os.path.join(BASE, "daemon.log"), "a", buffering=1)
log.write(f"--- start {time.ctime()}\n")

ws = None
for i in range(60):  # HTTP 403 = user has not clicked Allow yet; keep retrying
    try:
        ws = connect(f"ws://127.0.0.1:{port}{path}", open_timeout=60, max_size=2**28)
        break
    except Exception as e:
        log.write(f"connect fail {i}: {e}\n"); time.sleep(5)
if ws is None:
    raise SystemExit("could not connect")
log.write("connected\n")
_id = [0]

def cdp(method, sid=None, timeout=60, **params):
    _id[0] += 1
    mid = _id[0]
    msg = {"id": mid, "method": method, "params": params}
    if sid: msg["sessionId"] = sid
    ws.send(json.dumps(msg))
    end = time.time() + timeout
    while time.time() < end:
        r = json.loads(ws.recv(timeout=max(1, end - time.time())))
        if r.get("id") == mid:
            if "error" in r: raise RuntimeError(r["error"])
            return r.get("result", {})
    raise TimeoutError(method)

def ev(sid, expr, timeout=60):
    r = cdp("Runtime.evaluate", sid, timeout, expression=expr, returnByValue=True, awaitPromise=True)
    return r.get("result", {}).get("value")

G = {"cdp": cdp, "ev": ev, "json": json, "time": time, "STATE": {}}
open(os.path.join(BASE, "ready"), "w").write("ok")
while True:
    for jf in sorted(glob.glob(os.path.join(JOBS, "*.py"))):
        code = open(jf, encoding="utf-8").read()
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(code, G)
        except Exception:
            buf.write("\nERROR:\n" + traceback.format_exc())
        open(jf[:-3] + ".out", "w", encoding="utf-8").write(buf.getvalue())
        os.replace(jf, jf + ".done")  # replace: os.rename crashes on Windows when a job name is reused
    time.sleep(0.5)
