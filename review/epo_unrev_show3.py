# show chunk N without engine frame texts (rebuilt from slots at each pass)
import re, subprocess, sys
out = subprocess.run([sys.executable, '/home/user/work/review/' + (sys.argv[2] if len(sys.argv) > 2 else 'epo_unrev_show2.py'), sys.argv[1]], capture_output=True, text=True).stdout.splitlines()
F = re.compile(r'^\d+ \| (Fill the gap:|That is the meaning of “|Which word means:|What does “)')
k = [l for l in out if not F.match(l)]; print('\n'.join(k)); print(f'({len(out)-len(k)} frame lines hidden)')
