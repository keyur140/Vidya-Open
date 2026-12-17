import runpy
E = runpy.run_path('/home/user/work/review/decisions/urd_uB678.py')['E']
D = {i - 200: t for i, t in E.items() if 200 <= i < 300}
