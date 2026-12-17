import runpy
E = runpy.run_path('/home/user/work/review/decisions/urd_uB678.py')['E']
D = {i - 100: t for i, t in E.items() if 100 <= i < 200}
