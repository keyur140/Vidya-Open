# usage: prs_do.py batch  (reads decisions/prs_b<batch>.py with dict D, writes json, checks, applies, shows next)
import json,subprocess,sys,runpy
b=int(sys.argv[1]);R='/home/user/work/review/'
D=runpy.run_path(R+f'decisions/prs_b{b}.py')['D']
f=R+f'decisions/prs_b{b}.json'
json.dump({str(k):{'tr':v.replace('~','\u200c'),'why':'AI review: model text had wrong term, grammar, register or spelling (Dari, half-space)'} for k,v in D.items()},open(f,'w'),ensure_ascii=False,indent=1)
V='/home/user/work/vidya-open'
c=subprocess.run(['python3',R+'check_dec.py','prs',str(b),'100',f],cwd=V,capture_output=True,text=True);print(c.stdout[-1500:],c.stderr[-800:])
if 'fail' in c.stdout and ' 0 fail' not in c.stdout: sys.exit('CHECK FAIL')
print(subprocess.run(['python3','-m','vidya.engine.review_tool','apply','prs',str(b),f,'100'],cwd=V,capture_output=True,text=True).stdout)
print(subprocess.run(['python3','-m','vidya.engine.review_tool','show','prs',str(b+1),'100'],cwd=V,capture_output=True,text=True).stdout)
