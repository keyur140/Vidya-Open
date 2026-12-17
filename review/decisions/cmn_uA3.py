import runpy
X=runpy.run_path('/home/user/work/review/decisions/cmn_fillX.py')['X']
D=runpy.run_path('/home/user/work/review/decisions/cmn_fill.py')['fills'](3, X)
