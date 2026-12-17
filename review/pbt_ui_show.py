# Harness: apply Persian UI chunk N (if decisions exist) and show chunk N+1 with the Hindi reviewed text as a meaning reference.
import json, sys, subprocess, re
N = int(sys.argv[1])
r = subprocess.run([sys.executable, "/home/user/work/review/pbt_ui_do.py", str(N)], capture_output=True, text=True)
out = r.stdout + r.stderr
H = json.load(open("/home/user/work/vidya-open/vidya/mt_review/prs-ui.json", encoding="utf-8"))["items"]
for line in out.splitlines():
    m = re.match(r"(\d+) \| (.*?) \| (.*)$", line)
    if m and m.group(2) in H and len(m.group(2)) < 400: line += "   ## prs: " + H[m.group(2)].get("tr", "")
    print(line)
