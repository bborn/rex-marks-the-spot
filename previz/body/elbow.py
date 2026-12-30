import os,sys; os.environ['S26OUT']='/tmp/previz_elbow'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'s26n_anim.py')).read().split("if __name__=='__main__':")[0])
def bend(o,up,fo,ha,sg,EX):
    s=pt(o[up],[X0+sg*.110,.472,-.018]); e=pt(o[fo],[X0+sg*EX,.453,-.018]); w=pt(o[ha],[X0+sg*.260,.434,-.018]); a=un(e-s); b=un(w-e); return np.degrees(np.arccos(np.clip(a@b,-1,1))),np.linalg.norm(w-s)
if __name__=='__main__':
    for k,f in LF.items():
        a,b=SHOTS[k]
        for sd,idx,sg in (('R',(6,7,12),-1),('L',(3,4,5),1)):
            r=[(round(bend(leo_rig(f(u)),*idx,sg,.198)[0]),round(float(u),2)) for u in np.arange(0,b-a,1/8)]
            hi=[u for d,u in r if d>115]; print(k,sd,'max fold',max(r),'over 115 deg:',(hi[0],hi[-1],len(hi)) if hi else '-')
