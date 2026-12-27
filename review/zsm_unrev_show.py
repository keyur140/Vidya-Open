# Harness helper: show chunk N (100) of the Standard Malay unreviewed list.
import json, sys
todo = json.load(open("/home/user/work/review/zsm_unrev_p1.json", encoding="utf-8")); n = int(sys.argv[1]); S = 100
part = todo[n*S:(n+1)*S]; print(f"# unreviewed chunk {n} of {(len(todo)+S-1)//S} ({len(part)})")
for i, (e, t) in enumerate(part): print(f"{i} | {e} | {t}")
