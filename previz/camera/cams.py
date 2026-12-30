"""cams.py CARDS.json OUT.json : picks cameras for a scene without rendering.
Every shot is a locked tripod unless its card says "move": {"kind","from","to","why"} (move only when the action or story calls for it); a still version is always tried too.
For every shot it tries a few thousand setups against the baked characters, scores what a director would check, then chooses the best SEQUENCE (cuts count).
Output is the take list film/make_film.py reads: [support, mm, stop, shake, [[t,eye,look],...]] per shot, plus OUT.report.txt."""
import json,sys,os,struct,itertools,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); cards=json.load(open(sys.argv[1])); T=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')),cards['bake'])+'/'
HZ=48; ASP=16/9; GATE=36.0
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bsk(p,step):
    b=open(p,'rb').read(); nv,ni,nb,npz=struct.unpack('<4I',b[:16]); v=np.frombuffer(b,np.dtype([('p','<f4',3),('n','<f4',3),('t','<f4',2),('j','u1',4),('w','<f4',4)]),nv,16)[::step]; P=np.frombuffer(b,'<f4',npz*nb*12,16+nv*52+ni*4).reshape(npz,nb,3,4); return v,P
def pose(v,P,f):
    M=P[f][v['j']]; return np.einsum('nk,nkij,nj->ni',v['w'],M,np.c_[v['p'],np.ones(len(v))])
CH={k:bsk(T+k+'.bsk',s) for k,s in (('mia',260),('leo',150))}; EY=np.load(T+'eyes.npy'); WHO=['leo','mia','jet']
b=open(T+'track.bin','rb').read(); nn,ff=struct.unpack('<2I',b[:8]); TRK=np.frombuffer(b,'<f4',-1,8).reshape(ff,nn,3,4); PROPS=['bottle','cap','apple','bitten','blue','red','bag','pack']
HB={k:int(np.bincount(v['j'][np.arange(len(v)),v['w'].argmax(1)][v['p'][:,1]>np.percentile(v['p'][:,1],88)]).argmax()) for k,(v,_) in CH.items()}   # head bone of each child
rng=np.random.default_rng(0); U=rng.normal(size=(260,3)); U/=np.linalg.norm(U,axis=1)[:,None]
FERN=[(-1.35,-1.55,.70),(-.45,-2.05,.75),(.85,-1.75,.70),(1.65,-1.35,.72),(2.45,-.95,.90),(-2.15,-.75,.80),(-2.7,.7,.62),(2.75,.75,.62)]; TRUNK=[(-3.45,-3.7,1),(2.75,-3,1.08),(-2.05,-2.3,.62),(.55,-3.6,.62),(2.15,-2.3,.62)]
def moment(f):
    """everything the camera could see at bake frame f: points per character and named features"""
    o={}
    for k,(v,P) in CH.items():
        p=pose(v,P,f)
        if p[:,1].mean()<-3: continue
        M=P[f][HB[k]]; hd=p[(v['p'][:,1]>(.80 if k=='mia' else .56))]; e=EY[WHO.index(k),f]; fw=M[:,2]/np.linalg.norm(M[:,2]); up=M[:,1]/np.linalg.norm(M[:,1]); r=np.cross(up,fw); drop=.074 if k=='mia' else .085
        o[k]=dict(pts=p,top=hd[:,1].max(),head=(hd.min(0)+hd.max(0))/2,hh=(.27 if k=='mia' else .25),fw=fw,eyes=e,eL=e+r*.055,eR=e-r*.055,mouth=e-up*drop+fw*.02)
    e=EY[2,f]
    if e[1]>-3:
        Bm,Hm=TRK[f,0],TRK[f,1]; bd=(U*[.30,.44,.28]+[0,.42,0])@Bm[:,:3].T+Bm[:,3]; hd=(U*[.44,.36,.38]+[0,.32,.02])@Hm[:,:3].T+Hm[:,3]; fw=Hm[:,2]/np.linalg.norm(Hm[:,2]); up=Hm[:,1]/np.linalg.norm(Hm[:,1]); r=np.cross(up,fw); m=Hm[:,:3]@np.array([0,.16,.40])+Hm[:,3]
        o['jet']=dict(pts=np.r_[bd,hd],top=hd[:,1].max(),head=hd.mean(0),hh=.33,fw=fw,eyes=e+fw*.05,eL=e+r*.1+fw*.05,eR=e-r*.1+fw*.05,mouth=m)
    o['props']={n:TRK[f,nn-8+i,:,3] for i,n in enumerate(PROPS) if TRK[f,nn-8+i,1,3]>-3}
    return o
def view(eye,look,mm):
    d=look-eye; d/=np.linalg.norm(d,axis=-1,keepdims=True); r=np.cross(d,[0,1,0]); r/=np.linalg.norm(r,axis=-1,keepdims=True); u=np.cross(r,d); hw=.5*GATE/mm; return eye,r,u,d,hw
def proj(V,p):
    """p (n,3) seen by cameras (c,...): x,y in picture shares from the middle, depth"""
    e,r,u,d,hw=V; q=p[None]-e[:,None]; z=np.einsum('cni,ci->cn',q,d); zz=np.maximum(z,.05); x=.5*np.einsum('cni,ci->cn',q,r)/zz/hw[:,None]; y=.5*np.einsum('cni,ci->cn',q,u)/zz/hw[:,None]*ASP; return x,y,z
def candidates(c,S):
    """moves for one shot: where to stand, how high, which lens, how close, what the camera does"""
    who=c['focus']; ms=[S[0],S[len(S)//2],S[-1]]; ctr=[np.mean([m[k]['eyes'] if k in m else m['props'][k] for k in who if k in m or k in m['props']],0) for m in ms]; hh=np.mean([m[k]['hh'] for m in ms for k in who if k in m]); sp=np.mean([np.ptp([m[k]['eyes'][0] for k in who if k in m]) for m in ms]); L=c['b']-c['a']; out=[]
    for yaw,hgt,mm,frac,mv in itertools.product(np.radians(c.get('yaws',range(-65,66,13))),c.get('heights',[.38,.55,.72,.9,1.1]),c.get('lenses',[35,45,55,70]),c['size'],['lock']+([k for k in {'push':['push'],'pull':['pull'],'arc':['arc+','arc-'],'slide':['slide+','slide-']}[c['move']['kind']]] if c.get('move') and c['move'].get('why') else [])):
        d=hh/(frac*GATE/mm/ASP); dirn=np.array([np.sin(yaw),0,np.cos(yaw)]); drop=c.get('drop',.10)
        for side in (0,-.12,.12):
            r=np.array([dirn[2],0,-dirn[0]]); tw=GATE/mm*d; l0,l1=ctr[0].copy(),ctr[2].copy(); 
            for l in (l0,l1): l[1]-=drop*d*.35; l+=r*side*tw
            def at(l,dd,yy): e=np.array([l[0]+dd*np.sin(yy),0,l[2]+dd*np.cos(yy)]); e[1]=hgt; return e
            M=c.get('move') or {}; go=M.get('amount',.22)          # share of the distance a move covers
            if mv=='push': e0,e1=at(l0,d,yaw),at(l1,d*(1-go),yaw)
            elif mv=='pull': e0,e1=at(l0,d*(1-go),yaw),at(l1,d,yaw)
            elif mv[:3]=='arc': a=(1 if mv[-1]=='+' else -1)*go; e0,e1=at(l0,d,yaw),at(l1,d,yaw+a)
            elif mv[:5]=='slide': e0=at(l0,d,yaw); e1=e0+(1 if mv[-1]=='+' else -1)*r*go*d; l1=l0+(e1-e0)
            else: l0=l1=(l0+l1)/2; e0=e1=at(l0,d,yaw)
            out.append((mv,mm,frac,yaw,hgt,e0,e1,l0,l1))
    if c.get('pin'): p_=c['pin']; out=[x for x in out if x[1]==p_['mm'] and abs(np.degrees(x[3])-p_['yaw'])<1 and x[4]==p_['height'] and x[2]==p_['size']]       # a framing the director has already approved
    return out
def ease(u): return u      # BloodGrip adds the weight; marks sit outside the cut so the move is already under way
def score(c,cand,S,ts):
    L=c['b']-c['a']; E0,E1,L0,L1=[np.array([x[i] for x in cand]) for i in (5,6,7,8)]; mm=np.array([x[1] for x in cand],float); n=len(cand); cost=np.zeros(n); why={}
    def add(name,x): why.setdefault(name,np.zeros(n)); why[name]+=x/len(ts)
    traj=[]
    for t,m in zip(ts,S):
        M=c.get('move') or {}; uu=float(ss(M.get('from',0),M.get('to',L),t)); e=E0+(E1-E0)*uu; l=L0+(L1-L0)*uu; V=view(e,l,mm)
        P=[];lab=[]
        for k in ('mia','leo','jet'):
            if k in m: P.append(m[k]['pts']); lab+= [k]*len(m[k]['pts'])
        P=np.concatenate(P); lab=np.array(lab); X,Y,Z=proj(V,P); near=(Z<.35).any(1); add('camera too near somebody',near*6.)
        # the set ends: sky card (x +-10.6, y -.25..8 at z -9.6), pond edge, ground
        for cx in (-1,1):
            for cy in (-1,1):
                ray=V[3]+V[1]*(cx*V[4])[:,None]+V[2]*(cy*V[4]/ASP)[:,None]; k=(-9.6-V[0][:,2])/np.minimum(ray[:,2],-1e-3); hx=V[0][:,0]+k*ray[:,0]; hy=V[0][:,1]+k*ray[:,1]; add('frame runs off the set',2.5*(np.clip((np.abs(hx)-9.8)/1.0,0,2)+(cy>0)*np.clip((hy-7.6)/.8,0,2)))
                if cy<0: g=V[0][:,1]/np.maximum(-ray[:,1],1e-3); gx,gz=V[0][:,0]+g*ray[:,0],V[0][:,2]+g*ray[:,2]; add('pond edge in frame',1.2*((gz>.85)&(ray[:,1]<0)))
        def seen(p,pad,own_r=.03,skip=None):
            x,y,z=proj(V,p[None]); x,y,z=x[:,0],y[:,0],z[:,0]; out=np.clip(np.maximum(np.abs(x)-(.5-pad),np.abs(y)-(.5-pad*1.5))/.08,0,3); r=own_r/np.maximum(z,.1)/(2*V[4])
            blk=((np.abs(X-x[:,None])<r[:,None])&(np.abs(Y-y[:,None])<r[:,None]*ASP)&(Z<z[:,None]-.07)&(lab!=skip)).sum(1); return x,y,z,out,np.clip(blk/3,0,1.5)
        sp=[k for a,b,k in c.get('says',[]) if a-.15<=t<=b+.15]
        for k in c['focus']+[x for x in c.get('also',[])]:
            w=1. if k in c['focus'] else .45
            if k in m:
                q=m[k]; x,y,z,o,bk=seen(q['eyes']+(.07*q['fw'] if k!='jet' else 0),.09,skip='jet' if k=='jet' else None); add(k+' out of frame',w*4*o); add(k+' face covered',w*3*bk)
                tx,ty,_=proj(V,np.array([[q['head'][0],q['top'],q['head'][2]]])); add('headroom',w*2.2*np.clip((ty[:,0]-.47)/.06,0,2)+w*.8*np.clip((.22-ty[:,0])/.3,0,1)*(k==c['focus'][0]))
                to=V[0]-q['eyes']; to/=np.linalg.norm(to,axis=1)[:,None]; fa=np.degrees(np.arccos(np.clip(to@q['fw'],-1,1))); lim=52 if k in sp else 78; add(k+(' turned away while talking' if k in sp else ' turned away'),w*(2.4 if k in sp else .9)*np.clip((fa-lim)/25,0,2))
                gx=(q['fw'][None]*V[1]).sum(1); add('off centre with nothing there',.9*np.clip((np.abs(x)-.17)/.1,0,2)*(len(c['focus'])==1 and not [a for a in c.get('also',[]) if a in m])); add('no room where they look',w*1.1*np.clip(x*np.sign(gx)-.10,0,.4)/.25*(np.abs(gx)>.35))
                if k in sp:
                    for ft in ('mouth','eL','eR'): add('mouth or eye hidden while talking',1.1*seen(q[ft]+.06*q['fw'],.05,.018)[4]*(1 if ft=='mouth' else .7))
            elif k in m['props']: x,y,z,o,bk=seen(m['props'][k],.05,.03); add(k+' out of frame',w*2.2*o); add(k+' covered',w*1.8*bk)
        for k in c.get('avoid',[]):
            if k in m: x,y,z=proj(V,m[k]['pts']); add('unwanted '+k+' in frame',1.2*((np.abs(x)<.5)&(np.abs(y)<.5)).mean(1)*((x**2+y**2)>0).any(1))
        hs=[k for k in ('mia','leo','jet') if k in m]
        for a,b in itertools.combinations(hs,2):
            xa,ya,za=[v[:,0] for v in proj(V,m[a]['head'][None])]; xb,yb,zb=[v[:,0] for v in proj(V,m[b]['head'][None])]; ra,rb=[.9*.5*m[k]['hh']/np.maximum(z_,.1)/(2*V[4]) for k,z_ in ((a,za),(b,zb))]; gap=np.hypot(xa-xb,(ya-yb)/ASP)-(ra+rb); inn=(np.abs(xa)<.55)&(np.abs(xb)<.55); add('heads overlap',1.5*np.clip(-gap/.06,0,2)*inn)
            for x_ in (xa,xb): add('head cut by frame edge',1.3*((np.abs(x_)+ra>.5)&(np.abs(x_)-ra*.8<.5)))
        if len(hs)>1 and len(c['focus'])>1:
            ex=[]
            for k in hs: xk,yk,zk=proj(V,m[k]['pts'][::5]); ex.append((np.where(zk>.05,xk,0).min(1),np.where(zk>.05,xk,0).max(1)))
            lo=np.min([q[0] for q in ex],0); hi=np.max([q[1] for q in ex],0); add('group not centred',1.6*np.clip((np.abs(lo+hi)/2-.04)/.12,0,2)); add('group touches the frame edge',1.0*(np.clip((-.47-lo)/.05,0,1)+np.clip((hi-.49)/.05,0,1))*(c['size'][0]<.26))
        if c['size'][0]<.26:       # wide shots stand on their feet: keep a strip of ground under shoes and bags
            fy=np.min([np.where(proj(V,m[k]['pts'])[2]>.05,proj(V,m[k]['pts'])[1],0).min(1) for k in hs],0)
            if 'pack' in m['props']: g=m['props']['pack']; fy=np.minimum(fy,proj(V,np.array([[g[0]+dx,0.,g[2]+.09] for dx in (-.1,.1)]))[1].min(1))
            add('feet or bag on the bottom edge',2.2*np.clip((-.445-fy)/.05,0,1.5))
        for fx,fz,s in FERN:       # leaves in front of anybody
            fp=np.array([[fx+a*s*.55,.18+.35*s*h,fz+b_*s*.55] for a in (-1,0,1) for b_ in (-1,0,1) for h in (0,.7,1.3)]); x,y,z=proj(V,fp); 
            for k in hs: xk,yk,zk=proj(V,m[k]['pts'][::9]); hit=((np.abs(x[:,:,None]-xk[:,None])<.03)&(np.abs(y[:,:,None]-yk[:,None])<.05)&(z[:,:,None]>.05)&(z[:,:,None]<zk[:,None])).any((1,2)); add('leaves across somebody',2.*hit)
            add('camera inside leaves',4.*(np.linalg.norm((V[0]-[fx,.3,fz])*[1,.7,1],axis=1)<.5*s))
        if 'jet' in hs and 'leo' in hs: add('low camera makes Jetplane look too big',1.6*np.clip((.50-V[0][:,1])/.15,0,1))
        fx_=np.mean([proj(V,m[k]['eyes'][None])[0][:,0] for k in (sp or c['focus'][:1]) if k in m] or [np.zeros(n)],0); fy_=np.mean([proj(V,m[k]['eyes'][None])[1][:,0] for k in (sp or c['focus'][:1]) if k in m] or [np.zeros(n)],0); traj.append((fx_,fy_,V[0].copy(),V[3].copy()))
    mvd=np.array([x[0]!='lock' for x in cand]); M=c.get('move') or {}; sd=np.linalg.norm(E1-E0,axis=1)/max(.1,M.get('to',L)-M.get('from',0))
    add('move too slow to notice',len(ts)*.8*np.clip((.05-sd)/.03,0,1)*mvd); add('move too fast',len(ts)*np.clip((sd-.35)/.2,0,2)*mvd); add('story move left out',len(ts)*.5*(~mvd)*bool(M)); add('not the size asked for',len(ts)*1.1*np.abs(np.log(np.array([x[2] for x in cand])/c['size'][len(c['size'])//2]))); add('angle flat to the line-up',len(ts)*.35*(np.abs(np.degrees([x[3] for x in cand]))<8)); add('height off eye level',len(ts)*.5*np.clip(np.abs(np.array([x[4] for x in cand])-c.get('eye',.72))/.35-.3,0,2)); add('wide lens near a face',len(ts)*.4*np.array([(x[1]<40)&(x[2]>.3) for x in cand]))
    return sum(why.values()),why,traj
def cut(A,ia,B,ib):
    """how badly shot A's end joins shot B's start"""
    ca,cb=A['cand'][ia],B['cand'][ib]; ta,tb=A['traj'][-1],B['traj'][0]; sh=[k for k in A['card']['focus']+A['card'].get('also',[]) if k in B['card']['focus']+B['card'].get('also',[]) and k in A['S'][-1] and k in B['S'][0]]; p=0; w=[]
    if sh:
        c0=A['S'][-1][sh[0]]['eyes']; a=ta[2][ia]-c0; b=tb[2][ib]-B['S'][0][sh[0]]['eyes']; an=np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1))); rt=(ca[2])/(cb[2]); rt=max(rt,1/rt)
        if an<30: x=2.4*(30-an)/30*(1 if rt<1.35 else .55 if rt<1.8 else .25); p+=x; w.append((x,'only %.0f degrees round, size x%.1f'%(an,rt)))
        if an>105: p+=1.5; w.append((1.5,'%.0f degrees is a big jump'%an))
        if rt<1.12: p+=.35; w.append((.35,'same size as the shot before'))
    j=np.hypot(tb[0][ib]-ta[0][ia],(tb[1][ib]-ta[1][ia])*.6); x=.9*max(0,j-.30)/.3; p+=x; w.append((x,'eye has to jump %.0f%% of the picture'%(j*100)))
    if ca[0]!='lock' and ca[0].rstrip('+-')==cb[0].rstrip('+-'): p+=.45; w.append((.45,'same move twice'))
    return p,w
def thin(m,k): return {a:(dict(q,pts=q['pts'][::k]) if a!='props' else q) for a,q in m.items()}
def one(c):
    L=c['b']-c['a']; ts=np.linspace(.1,L-.1,7); S=[moment(int((c['a']+t)*HZ)) for t in ts]; cand=candidates(c,S); n=len(cand)
    rough=np.concatenate([score(c,cand[i:i+700],[thin(S[k],12) for k in (0,3,6)],ts[[0,3,6]])[0] for i in range(0,n,700)]); cand=[cand[i] for i in np.argsort(rough)[:1400]]       # rough pass on every move, full pass on the best tenth
    co,wy,tr=zip(*[score(c,cand[i:i+700],S,ts) for i in range(0,len(cand),700)]); co=np.concatenate(co); keys_=set().union(*wy); why={k:np.concatenate([x.get(k,np.zeros(len(next(iter(x.values()))))) for x in wy]) for k in keys_}; tj=[tuple(np.concatenate([t[i][j] for t in tr]) for j in range(4)) for i in range(len(ts))]
    pick=[]; seen_={}       # keep variety: the best few of each move, side and size
    for i in np.argsort(co):
        k=(cand[i][0],round(np.degrees(cand[i][3])/13),cand[i][2])
        if k not in seen_: seen_[k]=1; pick.append(i)
        if len(pick)>=130: break
    print(c['name'],n,'moves tried, best alone %.2f'%co.min(),flush=True); return dict(card=c,S=[thin(m,40) for m in S],cand=[cand[i] for i in pick],cost=co[pick],why={k:v[pick] for k,v in why.items()},traj=[tuple(x[pick] for x in t) for t in tj],n=n)
def main():
    import multiprocessing
    with multiprocessing.get_context('fork').Pool(len(cards['shots'])) as p: R=p.map(one,cards['shots'],1)
    best=R[0]['cost'].copy(); back=[]
    for A,B in zip(R,R[1:]):
        M=np.array([[cut(A,i,B,j)[0] for i in range(len(A['cand']))] for j in range(len(B['cand']))])+best[None]; back.append(M.argmin(1)); best=M.min(1)+B['cost']
    path=[int(best.argmin())]
    for b_ in back[::-1]: path.append(int(b_[path[-1]]))
    path=path[::-1]; out=[]; rep=['total %.2f'%best.min()]
    SUP={'push':'.Dolly','pull':'.Dolly','arc':'.Dolly','slide':'.Slider','lock':'.Lock'}
    for A,i in zip(R,path):
        c=A['card']; mv,mm,fr,yaw,h,e0,e1,l0,l1=A['cand'][i]; L=c['b']-c['a']; r=lambda v:[round(float(x),3) for x in v]; M=c.get('move') or {}; marks=[[0,r(e0),r(l0)]] if mv=='lock' else [[M['from'],r(e0),r(l0)],[M['to'],r(e1),r(l1)]]
        out.append([SUP[mv.rstrip('+-')],mm,c.get('stop',2.0),0,marks]); w=sorted(((v[i],k) for k,v in A['why'].items() if v[i]>.05),reverse=True)[:4]
        rep.append('%s  %-6s %dmm  from %+.0f deg, %.2f m high, head %.0f%% of picture  score %.2f  %s'%(c['name'],mv,mm,np.degrees(yaw),h,fr*100,A['cost'][i],'; '.join('%s %.2f'%(k,v) for v,k in w))+('  WHY IT MOVES: '+c['move']['why'] if mv!='lock' else ''))
    for k in range(len(R)-1): p,w=cut(R[k],path[k],R[k+1],path[k+1]); rep.append('cut %s>%s %.2f %s'%(R[k]['card']['name'],R[k+1]['card']['name'],p,'; '.join('%s'%x[1] for x in w if x[0]>.05)))
    json.dump(out,open(sys.argv[2],'w'),indent=1); open(sys.argv[2]+'.report.txt','w').write('\n'.join(rep)); print('\n'.join(rep))
if __name__=='__main__': main()
