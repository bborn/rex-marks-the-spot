# scene26n.blood = clearing.blood's people and creature in a closer part of the forest, seven new BloodGrip takes, five props
import numpy as np,re,os
HERE=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(os.environ.get('PREVIZ_WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')),'bloodshot/'); K=open(HERE+'/clearing.blood').read()
def r(a,b,n=1):
    global K
    assert K.count(a)==n,(K.count(a),a[:90]); K=K.replace(a,b)
def cut(a,b,new):
    global K
    i=K.index(a); j=K.index(b,i); K=K[:i]+new+K[j:]
r('namespace bloodshot.scene26g','namespace bloodshot.scene26n')
for a in ('mia','mia_eyes','leo','leo_eyes','ear_l','ear_r','tongue'): r(f'target/s26v2/{a}.bsk',f'target/s26n/{a}.bsk')
r('target/s26v2/leo3.png','target/s26n/leo4.png')
# Mia's talking face, baked by previz/face/mia (rerun the faces step after any change to her body)
r('target/s26n/mia.bsk','target/s26n/mia_face.bsk'); r('target/s26/common/mia3.png','target/s26n/mia_face_c.png'); r('target/s26/common/mia3_rs.png','target/s26n/mia_face_rs.png')
# Leo's talking face, same source; its own texture layout, so all four files go together
r('target/s26n/leo.bsk','target/s26n/leo_face.bsk'); r('target/s26n/leo4.png','target/s26n/leo_face_c.png'); r('target/s26/common/leo3_rs.png','target/s26n/leo_face_rs.png'); r('target/people/leo_n.jpg','target/s26n/leo_face_n.png')
r('target/s26v2/track.bin','target/s26n/track.bin'); r('LENGTH_MS: u64 = 32000','LENGTH_MS: u64 = 46000')
AT=[(0,6),(6,12),(12,19),(19,26),(26,33),(33,39),(39,46)]; E=np.load(F+'target/s26n/eyes.npy')
def seat(i,k,t):
    for n in sorted(range(7),key=lambda n:abs(n-i)):
        a,b=AT[n]; q=t if n==i else (a if n>i else b-.05); p=E[k][int(q*48)]
        if p[1]>-5: return p
rows=[[seat(i,k,t) for k in range(3)] for i,(a,b) in enumerate(AT) for t in np.arange(a,b,1/24)]
cut('priv const EYES','priv fn eyes_of',f'priv const EYES: [f64; {len(rows)*9}] = [\n    '+',\n    '.join(', '.join('%.3f'%x for p in R for x in p) for R in rows)+'\n]\n')
r(', 599)',f', {len(rows)-1})'); r('looks_at: if t > 1.3 && t < 2.28 { mia } else { jet }','looks_at: jet'); r('if t.to_f64() < k.to_s - 0.001 || k.to_s > 24.9','if t.to_f64() < k.to_s - 0.001 || k.to_s > 45.9')
f=lambda p:'bloodgrip.v3(%.3f, %.3f, %.3f)'%tuple(p)
# support, mm, stop, shake, marks (t relative to the shot, eye, look)
# locked unless the story asks for a move. One mark on .Lock = a tripod, dead still.
S=[('.Lock',45,2.0,0,[(0,(-.30,.83,3.75),(.12,.525,-.05))]),
   ('.Lock',54,1.6,0,[(0,(1.14,.81,1.64),(-.105,.745,-.14))]),
   ('.Dolly',52,1.35,0,[(-.5,(.08,.66,2.16),(.03,.64,.10)),(4.5,(.08,.66,2.16),(.03,.64,.10)),(6.6,(.07,.68,1.66),(.03,.655,.10))]),   # holds, then closes in on "it's... fine"
   ('.Lock',46,1.6,0,[(0,(.72,.39,2.17),(.42,.51,0))]),
   ('.Lock',42,2.4,0,[(0,(-.85,.91,3.05),(.22,.53,-.05))]),
   ('.Lock',50,1.35,0,[(0,(.95,.68,2.05),(.31,.565,.05))]),
   ('.Lock',40,2.8,0,[(0,(.45,.55,3.30),(.18,.60,-.05))])]
import json,sys; CAMS=sys.argv[1] if len(sys.argv)>1 else HERE+'/../camera/snacks.json'
if os.path.exists(CAMS): S=json.load(open(CAMS))
code='priv fn takes(hold: str) -> Vec<bloodgrip.Take> fails { bloodgrip.Error } {\n    let out: Vec<bloodgrip.Take> = []\n'
for (a,b),(sup,mm,st,sh,M) in zip(AT,S):
    code+=f'    {{\n        let s = bloodgrip.Shot.on({sup})\n        s.mm = {float(mm)}\n        s.stop = {st}\n        s.operator.shake = {float(sh)}\n'+''.join(f'        s.mark({a+t:.2f}, {f(e)}, {f(l)})\n' for t,e,l in M)+f'        out.push(s.take({float(a)}, {float(b)})?)\n    }}\n'
cut('priv fn takes(','pub fn main()',code+'    out\n}\n')
cut('            seq.seek(bloodshot.ms(0000))','            seq.seek(bloodshot.ms(LENGTH_MS))',''.join(f'            seq.seek(bloodshot.ms({a*1000}))\n            let _ = seq.beat("{n}")\n' for (a,_),n in zip(AT,('Thirsty','Gross','Fine','Lap','Apple','Candy','Wild'))))
r('exposure: 1.22','exposure: 1.55')
r('title: "Scene 26"','title: "Scene 26 snacks"')
# ---- props
r('// ---------------------------------------------------------------- swamp\n','''// ---------------------------------------------------------------- snacks
/// kind 0 bottle, 1 cap, 2 apple, 3 apple with a bite out, 4 sweet, 5 bag of sweets, 6 backpack
@derive(Copy)
priv struct Snack { kind: u32 }
impl bloodshot.SdfField for Snack {
    fn dist(f: Snack, p: bloodshot.V3) -> f32 {
        let k = f.kind
        let flat = std.f32.sqrt(p.x * p.x + p.z * p.z)
        if k == 0u32 {
            let d = bloodshot.sdf_cylinder(p, v(0.0, -0.054, 0.0), v(0.0, 0.026, 0.0), 0.0290) - 0.003
            d = melt(d, cone(p, v(0.0, 0.026, 0.0), v(0.0, 0.050, 0.0), 0.026, 0.0195), 0.010)
            d = low(d, bloodshot.sdf_cylinder(p, v(0.0, 0.062, 0.0), v(0.0, 0.074, 0.0), 0.0225))
            return high(d, -bloodshot.sdf_cylinder(p, v(0.0, 0.050, 0.0), v(0.0, 0.090, 0.0), 0.0180))
        }
        if k == 1u32 { return bloodshot.sdf_cylinder(p, v(0.0, -0.007, 0.0), v(0.0, 0.008, 0.0), 0.0235) - 0.001 }
        if k == 2u32 || k == 3u32 {
            let d = ell(p, v(0.0, 0.0, 0.0), v(0.037, 0.034, 0.037))
            d = high(d, -ell(p, v(0.0, 0.040, 0.0), v(0.012, 0.015, 0.012)))
            if k == 3u32 { for i in 0..3 { d = high(d, 0.0165 - p.sub(v(0.037, 0.010 - 0.004 * (i % 2).to_f32(), -0.018 + 0.018 * i.to_f32())).length()) } }
            return low(d, cone(p, v(0.0, 0.024, 0.0), v(0.005, 0.048, 0.0), 0.0022, 0.0028))
        }
        if k == 4u32 {
            let d = cone(p, v(0.0, -0.006, 0.0), v(0.0, 0.004, 0.0), 0.0085, 0.0085)
            d = melt(d, p.sub(v(0.0, 0.0145, 0.0)).length() - 0.0080, 0.004)
            for s in [-1.0f32, 1.0f32] { d = melt(d, cone(p, v(0.0, 0.002, 0.0), v(0.0130 * s, 0.006, 0.0), 0.0042, 0.0042), 0.003) }
            return d
        }
        if k == 5u32 {
            let q = v(p.x, p.y, p.z + 0.004 * std.f32.sin(60.0 * p.x))
            let d = bloodshot.sdf_round_box(q, v(0.040, 0.056, 0.004 + 0.012 * ui.clamp01(1.0 - p.y * p.y / 0.0031)), 0.004)
            return high(d, p.y - 0.050 - 0.003 * std.f32.sin(300.0 * p.x))
        }
        let d = bloodshot.sdf_round_box(p.sub(v(0.0, 0.118, 0.0)), v(0.098 - 0.30 * high(p.y - 0.15, 0.0), 0.112, 0.056), 0.048)
        d = high(d, -bloodshot.sdf_round_box(p.sub(v(0.0, 0.235, 0.0)), v(0.060, 0.050, 0.012), 0.010))
        d = melt(d, bloodshot.sdf_round_box(p.sub(v(0.0, 0.080, 0.062)), v(0.066, 0.052, 0.022), 0.018), 0.008)
        d = low(d, bloodshot.sdf_torus(v(p.x, p.z + 0.058, p.y - 0.225), 0.024, 0.0055))
        high(d, -p.y) + 0.0 * flat
    }
}
priv fn snack_tint(k: u32, p: bloodshot.V3) -> bloodshot.V3 {
    if k == 0u32 {
        if std.f32.abs(p.y + 0.012) < 0.024 { return srgb(248u8, 246u8, 240u8) }
        return if p.y > 0.046 { srgb(226u8, 224u8, 216u8) } else { srgb(176u8, 122u8, 88u8) }
    }
    if k == 1u32 { return srgb(48u8, 100u8, 196u8) }
    if k == 2u32 || k == 3u32 {
        if p.y > 0.0300 && p.x * p.x + p.z * p.z < 0.00005 { return srgb(84u8, 56u8, 32u8) }
        let q = v(p.x / 0.037, p.y / 0.034, p.z / 0.037).length()
        return blend(srgb(250u8, 238u8, 200u8), srgb(204u8, 34u8, 34u8), if k == 2u32 || p.x < 0.012 { 1.0 } else { soft(0.93, 0.975, q) })
    }
    if k == 5u32 { return blend(srgb(250u8, 212u8, 40u8), srgb(40u8, 96u8, 200u8), soft(-0.004, 0.004, p.y + 0.018 + 0.010 * std.f32.sin(70.0 * p.x))) }
    let seam = soft(0.004, 0.007, std.f32.abs(p.y - 0.128)) 
    let c = if p.z > 0.066 { srgb(250u8, 150u8, 44u8) } else { srgb(44u8, 104u8, 178u8) }
    if p.y > 0.20 && p.z > -0.045 && p.z < 0.014 && p.z > -0.014 && p.x * p.x < 0.0042 { return srgb(26u8, 40u8, 62u8) }
    c.mul(0.55 + 0.45 * seam)
}
priv fn snack(mut g: bloodshot.Geometry3D, k: u32) -> bloodshot.MeshId needs { std.tasks.Tasks } fails { bloodshot.Error } {
    let c = if k == 6u32 { 0.0036 } else if k == 5u32 { 0.0016 } else if k == 4u32 || k == 1u32 { 0.0009 } else { 0.0014 }
    let box = if k == 6u32 { cube(v(-0.15, -0.012, -0.10), v(0.15, 0.27, 0.11), c) } else if k == 4u32 { cube(v(-0.021, -0.018, -0.012), v(0.021, 0.026, 0.012), c) } else if k == 1u32 { cube(v(-0.028, -0.012, -0.028), v(0.028, 0.013, 0.028), c) } else { cube(v(-0.047, -0.064, -0.047), v(0.047, 0.084, 0.047), c) }
    let s = carve(Snack { kind: k }, box)?
    for p in s.mesh.positions { s.paint.push(bloodshot.Paint3D { tint: if k == 4u32 { v(1.0, 1.0, 1.0) } else { snack_tint(k, p) }, source: p }) }
    paint_mesh(mut g, move s)?
}

// ---------------------------------------------------------------- swamp
''')
r('    props: Vec<Prop>\n}','    props: Vec<Prop>, snacks: [bloodshot.MeshId; 8]\n}')
r('        props: move props,','        snacks: [snack(mut g, 0u32)?, snack(mut g, 1u32)?, snack(mut g, 2u32)?, snack(mut g, 3u32)?, sweet, sweet, snack(mut g, 5u32)?, snack(mut g, 6u32)?]\n        props: move props,')
r('    let none = bloodshot.Map3D {}\n','    let none = bloodshot.Map3D {}\n    let sweet = snack(mut g, 4u32)?\n')
r('    for q in r.props { s.instance(q.mesh','''    for i in 0..8 {
        let tint = if i == 4 { srgb(36u8, 110u8, 226u8) } else if i == 5 { srgb(226u8, 34u8, 40u8) } else { v(1.0, 1.0, 1.0) }
        let shiny = i < 4
        s.moving_instance(r.snacks[i], r.moves.at(16 + i, t_ns), r.moves.at(16 + i, t_ns + POSE_NS), bloodshot.Material3D { albedo: tint, roughness: if shiny { 0.38 } else { 0.75 }, clearcoat: if shiny { 0.4 } else { 0.0 }, coat_roughness: 0.2 })
    }
    for q in r.props { s.instance(q.mesh''')
# ---- another part of the forest: big trunks close behind, no glowing mushrooms, clear floor round the four of them
i=K.index("    // Jetplane's hide: a clump"); j=K.index('    let spots = [',i); K=K[:i]+K[j:]
i=K.index('    let spots = ['); j=K.index('    let grass = [',i)
K=K[:i]+'''    // Roots and trunks close behind them: no open sky for anything with wings.
    let near = [v(-2.05, -2.30, 0.62), v(0.55, -3.60, 0.62), v(2.15, -2.30, 0.62), v(-1.05, -5.40, 0.75), v(1.75, -6.0, 0.8), v(-3.6, -2.4, 0.8), v(3.9, -3.0, 0.8), v(-3.0, -6.6, 0.9)]
    for i in 0..near.len() { props.push(Prop { mesh: if i % 2 == 0 { trunk_a } else { trunk_b }, at: seat(near[i].x, near[i].y, 1.3 * i.to_f32() + 0.4, near[i].z), kind: 0u32 }) }
    let spots = [
        v(-1.35, -1.55, 0.70), v(-0.45, -2.05, 0.75), v(0.85, -1.75, 0.70), v(1.65, -1.35, 0.72), v(2.45, -0.95, 0.90), v(-2.15, -0.75, 0.80), v(0.25, -3.6, 0.9), v(-1.6, -3.3, 1.0)
        v(2.3, -3.4, 1.0), v(-2.7, 0.7, 0.62), v(2.75, 0.75, 0.62), v(-3.0, -3.1, 1.1), v(3.3, -4.4, 1.1), v(1.45, -3.1, 0.85)
    ]
    for i in 0..spots.len() { props.push(Prop { mesh: ferns[i % 3], at: seat(spots[i].x, spots[i].y, 1.7 * i.to_f32(), spots[i].z), kind: 1u32 }) }
'''+K[j:]
r('let left = i % 2 == 0\n','let left = i % 2 == 0\n        if i < 26 { continue }\n'); r('let z = -2.1 + 0.7 * signed(kk + 1)','let z = -3.4 + 0.7 * signed(kk + 1)')
r('v(2.35, -1.05, 0.55), ','v(2.45, -1.45, 0.45), '); r('v(1.62, 0.75, 0.15), ',''); r('v(1.15, 0.85, 0.05), ','')
open(F+'src/examples/flagship/scene26n.blood','w').write(K)
