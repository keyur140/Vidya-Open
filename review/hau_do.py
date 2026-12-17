# usage: hau_do.py batch  (reads decisions/hau_b<batch>.py with dict D, writes json, checks, applies, shows next)
import json,subprocess,sys,runpy
b=int(sys.argv[1]);R='/home/user/work/review/'
D=runpy.run_path(R+f'decisions/hau_b{b}.py')['D']
f=R+f'decisions/hau_b{b}.json'
json.dump({str(k):{'tr':v,'why':'AI review: model text had wrong term, grammar, register or spelling (Hausa)'} for k,v in D.items()},open(f,'w'),ensure_ascii=False,indent=1)
V='/home/user/work/vidya-open'
c=subprocess.run(['python3',R+'check_dec.py','hau',str(b),'100',f],cwd=V,capture_output=True,text=True);print(c.stdout[-1500:],c.stderr[-800:])
if 'fail' in c.stdout and ' 0 fail' not in c.stdout: sys.exit('CHECK FAIL')
print(subprocess.run(['python3','-m','vidya.engine.review_tool','apply','hau',str(b),f,'100'],cwd=V,capture_output=True,text=True).stdout)
print(subprocess.run(['python3',R+'hau_show.py',str(b+1)],cwd=V,capture_output=True,text=True).stdout)
