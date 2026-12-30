import sys,re
src=open(sys.argv[1]).read().split("if __name__=='__main__'")[0]; import os; os.environ['S26OUT']='/tmp/previz_bounce'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
exec(src)
def stat(P):
    P=np.array(P)*1000; v=P[:,1]; d=np.diff(v); s=np.sign(np.where(abs(d)<.3,0,d)); s=s[s!=0]; turns=int((np.diff(s)!=0).sum()); k=np.ones(13)/13; sm=np.convolve(np.pad(v,6,'edge'),k,'valid'); return 'range %4.0f  fast-bob rms %5.1f peak %5.1f  reversals %d'%(np.ptp(v),(v-sm).std(),abs(v-sm).max(),turns)
for k,(a,b) in SHOTS.items():
    T=np.arange(0,b-a,1/24)
    O=[leo_rig(LF[k](u)) for u in T]
    print(k,'LEO head',stat([pt(o[15],L['eL'].c) for o in O]))
    if k in JF:
        Q=[JF[k](u) for u in T]; print(k,'JET head',stat([pt(jet_pose(q)[1],[0,.165,.46]) for q in Q])); print(k,'JET body',stat([[0,q['at'][1]+q['lift']*JS,0] for q in Q]))
