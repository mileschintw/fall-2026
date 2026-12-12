"""Submit PDFs to Canvas online_upload assignments (my own submission).

    python scripts/canvas_submit.py <course_id> <out.json> <assignment_id>=<file.pdf> [...]

Builds a temp snippet = data prefix + scripts/browser/canvas_submit_upload.js and runs it with pw_run.py
(the base64 is too long for a --pre argument on Windows). Exit codes follow pw_run.py (3 = login expired).
"""
import base64, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
course, out, pairs = sys.argv[1], sys.argv[2], sys.argv[3:]
ups = []
for p in pairs:
    aid, path = p.split("=", 1)
    f = Path(path)
    ups.append({"assignment_id": int(aid), "name": f.name, "b64": base64.b64encode(f.read_bytes()).decode()})
prefix = f"window.COURSE={int(course)};\nwindow.UPLOADS={json.dumps(ups)};\n"
body = (ROOT / "scripts/browser/canvas_submit_upload.js").read_text(encoding="utf-8")
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as t:
    t.write(prefix + body)
try:
    r = subprocess.run([sys.executable, str(ROOT / "scripts/pw_run.py"), t.name, out,
                        "--url", f"https://canvas.uw.edu/courses/{course}"], cwd=ROOT)
finally:
    Path(t.name).unlink(missing_ok=True)
sys.exit(r.returncode)
