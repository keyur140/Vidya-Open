# helper: Fill items + bare X items of a chunk of list A from cmn_fillX/ store
import runpy, json
X=runpy.run_path('/home/user/work/review/decisions/cmn_fillX.py')['X']
F=runpy.run_path('/home/user/work/review/decisions/cmn_fill.py')
def auto(chunk):
    D=F['fills'](chunk, X)
    for i,(e,_) in enumerate(F['A'][chunk*100:(chunk+1)*100]):
        if e in X: D[i]=X[e]
    return D
