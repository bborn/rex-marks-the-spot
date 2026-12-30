"""autofoley.py ANIM.py OUTDIR [DIALOGUE.wav] : finds sound events in a guide animation and renders them with BloodSynth.
Reads the pose functions (LF boys, JF creature, props) at 48 steps a second; nothing is timed by hand. Free, offline.
Rules: landing, spin, shuffle, tongue on a wet prop or sweet, bite, cap off, thing out of a bag, paper bag moved, big body move.
Writes events.json, effects.wav, forest.wav, mix.wav (with the dialogue, if given)."""
import json,os,subprocess,sys,numpy as np
from scipy.io import wavfile
ANIM,O=sys.argv[1:3]; DLG=sys.argv[3] if len(sys.argv)>3 else None; os.makedirs(O,exist_ok=True); O=os.path.abspath(O)
H=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')),'bloodsynth'); W=H+'/target/auto'; os.makedirs(W,exist_ok=True); SR=48000; R_=48; RUN_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','container','run.sh')
os.environ['S26OUT']='/tmp/foley_unused'; os.chdir(os.path.dirname(os.path.abspath(ANIM))); sys.path.insert(0,'.')
__file__=os.path.abspath(os.path.basename(ANIM))
exec(open(__file__).read().split("if __name__=='__main__'")[0])
DUR=max(b for a,b in SHOTS.values()); EV=[]
def ev(k,u,kind,peak,**x): EV.append(dict(shot=k,u=round(float(u),3),t=round(float(SHOTS[k][0]+u),3),kind=kind,peak=round(float(peak),1),**x))
def runs(m):
    m=np.r_[False,m,False].astype(int); d=np.diff(m); return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
def peaks(v,lo,gap):
    out=[]
    for i in range(1,len(v)-1):
        if v[i]>=lo and v[i]>=v[i-1] and v[i]>v[i+1] and (not out or i-out[-1]>=gap): out.append(i)
    return out
for k,(a,b) in SHOTS.items():
    T=np.arange(0,b-a,1/R_); Q=[LF[k](u) for u in T]; OO=[leo_rig(q) for q in Q]; P=np.array([props(k,u,o) for u,o in zip(T,OO)]); vis=P[:,:,1,3]>-5; pos=P[:,:,:3,3]
    x0=np.mean([q['at'][0] for q in Q]); pan=lambda x:float(np.clip((x-.12)*.45,-.6,.6))
    # boy: big body move = cloth
    ch=np.array([o[1][:3,:3]@[0,0,1.] for o in OO]); sp=np.r_[0,np.linalg.norm(np.diff(ch,axis=0),axis=1)]*R_; sp=np.convolve(sp,np.ones(7)/7,'same')
    for i,j in runs(sp>1.6): ev(k,T[i],'cloth',-27+min(5,2*(sp[i:j].max()-1.6)),len=max(.25,(j-i)/R_),pan=pan(x0))
    # things: 0 bottle 1 cap 2 apple 3 bitten apple 4,5 sweets 6 paper bag
    if vis[:,0].any() and not vis[0,0]: i=int(np.argmax(vis[:,0])); ev(k,max(0,T[i]-.45),'rummage',-22,len=.5,pan=pan(pos[i,0,0])); ev(k,T[i],'clink',-27,pan=pan(pos[i,0,0]))
    both=vis[:,0]&vis[:,1]
    if both.any():
        d=np.where(both,np.linalg.norm(pos[:,1]-pos[:,0],axis=1),0); d0=d[both][0]; off=np.where(both&(d>d0+.006))[0]
        if len(off): ev(k,T[off[0]]-.32,'twist',-27,pan=pan(pos[off[0],0,0])); ev(k,T[off[0]],'pop',-19,pan=pan(pos[off[0],0,0]))
    if vis[:,2].any() and vis[:,3].any(): i=int(np.argmax(vis[:,3])); ev(k,T[i]-.02,'bite',-13,pan=pan(pos[i,3,0])); [ev(k,T[i]+s,'chew',-23,pan=pan(pos[i,3,0])) for s in (.18,.28)]
    for n in (4,5):
        if vis[:,n].any() and not vis[0,n] and vis[:,6].any(): i=int(np.argmax(vis[:,n])); [ev(k,max(0,T[i]-s),'crinkle',-21-j,pan=pan(pos[i,n,0])) for j,s in enumerate((.42,.26,.10))]
    if k in JF:
        J=[JF[k](u) for u in T]; at=np.array([q['at'] for q in J]); y=at[:,1]-at[:,1].min(); yaw=np.unwrap([q['yaw'] for q in J]); jp=pan(at[:,0].mean())
        for i,j in runs(y>.004):
            h=y[i:j].max(); turn=abs(yaw[min(j,len(yaw)-1)]-yaw[i])
            if turn>2: ev(k,T[i],'whoosh',-22,len=(j-i)/R_,pan=jp)
            ev(k,T[min(j,len(T)-1)],'land',-15+20*np.log10(min(1,h/.14)**.5),pan=jp)
        v=np.r_[0,np.linalg.norm(np.diff(at[:,[0,2]],axis=0),axis=1)]*R_*(y<.004)
        for i,j in runs(v>.22): [ev(k,s,'step',-26,pan=jp) for s in np.arange(T[i]+.03,T[j-1]+.01,.17)]
        tl=np.array([q['tongue'][0] for q in J]); tip=np.array([pt(jet_pose(q)[1]@tongue_bones(*q['tongue'])[-1],[0,-.02,TL*.84]) for q in J])
        for n,wet in ((0,True),(4,False),(5,False)):
            if not vis[:,n].any(): continue
            tgt=pos[:,n]+(P[:,n,:3,1]*.074 if wet else 0); dd=np.where(vis[:,n],np.linalg.norm(tip-tgt,axis=1),9.); near=dd<.06
            if wet: [ev(k,T[i]-.02,'lap',-21-(c%3),n=c,pan=jp) for c,i in enumerate(peaks(np.where(near,tl,0),.5,8))]
            elif near.any(): i=int(np.argmax(dd<dd.min()+.004)); g=np.where(np.array([q['shut'] for q in J])[i:]>.8)[0]; ev(k,T[i],'lap',-21,n=0,pan=jp); len(g) and ev(k,T[i+g[0]],'gulp',-23,pan=jp)
K=dict(cloth=lambda e:[('Fabric drag',e['len'],dict(pitch=.45,roughness=.6,color=.45))],rummage=lambda e:[('Fabric drag',e['len'],dict(pitch=.55,roughness=.8))],clink=lambda e:[('gesture.glass-rim',.35,dict(pitch=.6,force=.3))],
 twist=lambda e:[('gesture.strap-peel',.28,dict(force=.3))],pop=lambda e:[('Pop',.25,dict(pitch=.55))],bite=lambda e:[('Stress crack',.22,dict(pitch=.62,color=.6,scale=.25)),('gesture.gravel-crunch',.22,dict(pitch=.7,wetness=.5,scale=.2))],
 chew=lambda e:[('gesture.gravel-crunch',.12,dict(pitch=.65,wetness=.7,scale=.15))],crinkle=lambda e:[('gesture.paper-crumple',.24,dict(pitch=.7,force=.4,scale=.3))],whoosh=lambda e:[('Swipe',max(.2,e['len']),dict(pitch=.35))],
 land=lambda e:[('gesture.padded-drop',.40,dict(pitch=.27,force=.7,surface=9))],step=lambda e:[('gesture.bare-foot',.25,dict(force=.45,pitch=.3,surface=9))],gulp=lambda e:[('Bubble plume',.22,dict(pitch=.3,force=.4))],
 lap=lambda e:[('Tap',.16,dict(surface=12,wetness=1.,interaction=1,scale=.25,color=.35,pitch=.40+.05*(e['n']%4),force=.4))])
EV.sort(key=lambda e:e['t']); C=[]
for e in EV:
    for m,(s,l,p) in enumerate(K[e['kind']](e)): C.append(('effects',max(0,e['t']),e['peak']-4*m,dict(dict(sound=s,length=int(l*SR),seed=41+len(C),pan=e['pan'],dc_filter=True,fade_out=int(min(.08,l*.3)*SR)),**p)))
step=18.5; n=0; t=0.
while t<DUR-1:
    l=min(27.,DUR-t+.0); last=t+l>=DUR-.01
    for s,p,pn in ((.35,.25,-.4),(.52,.2,.4)): C.append(('forest',t,('rms',-51),dict(sound='Gale',length=int(l*SR),seed=300+n,pitch=s,force=p,color=.4,evolution=.6,pan=pn,environment=1,dc_filter=True,fade_in=int(min(l/3,1.5 if t==0 else 2.5)*SR),fade_out=int(min(l/3,1. if last else 5.)*SR)))); n+=1
    if last: break
    t+=step
rng=np.random.default_rng(7)
for i,t in enumerate(np.arange(.5,DUR-3.2,5.3)): C.append(('forest',t,-46,dict(sound='gesture.insect-trill',length=int(3.2*SR),seed=500+i,distance_m=14.,pan=(-.6,.5,-.2)[i%3],environment=1,fade_in=int(.8*SR),fade_out=int(1.2*SR),force=.35)))
for i,t in enumerate(np.arange(4.9,DUR-1,10.5)): C.append(('forest',t+rng.uniform(-1,1),-38,dict(sound='gesture.bullfrog',length=int(.9*SR),seed=70+i,distance_m=18.,pan=float(rng.uniform(-.7,.7)),environment=1,room=.4)))
a=[]
for i,(_,_,_,c) in enumerate(C): json.dump([dict(c,at=0,gain_db=0.)],open(f'{W}/s{i}.json','w')); a+=[f'target/auto/s{i}.json',f'target/auto/s{i}.wav']
r=subprocess.run([RUN_,"sound",'target/foley',str(30*SR)]+a,capture_output=True,text=True); assert r.returncode==0,(r.stderr,r.returncode)
N=int(round(DUR*SR)); st={k:np.zeros((N,2)) for k in('effects','forest')}; db=lambda x:20*np.log10(max(x,1e-9))
for i,(s,t,p,c) in enumerate(C):
    x=wavfile.read(f'{W}/s{i}.wav')[1][:c['length']].astype(float); assert abs(x).max()>1e-5,('silent',c); g=p[1]-db(np.sqrt((x**2).mean())) if isinstance(p,tuple) else p-db(abs(x).max()); o=round(t*SR); m=min(len(x),N-o); st[s][o:o+m]+=x[:m]*10**(g/20)
mix=st['effects']+st['forest']
if DLG: d=wavfile.read(DLG)[1].astype(float); d=d if d.ndim==2 else np.c_[d,d]; m=min(N,len(d)); mix[:m]+=d[:m]
pk=abs(mix).max(); mix*=min(1,10**(-1/20)/pk); json.dump(EV,open(O+'/events.json','w'),indent=0)
for n,x in dict(st,mix=mix).items(): wavfile.write(f'{O}/{n}.wav',SR,x.astype('<f4'))
for k in SHOTS: print(k,'  '.join(f"{e['kind']}@{e['u']:.2f}" for e in EV if e['shot']==k))
print(len(EV),'events, peak %.1f dB'%db(abs(mix).max()))
