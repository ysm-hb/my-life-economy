"""새 그림 시험 장면: 불이 깜박일 때마다 가까워진다. python look_test.py 폴더 첫프레임 끝프레임 간격 표본수 크기%"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
reset(); random.seed(4); Pup=[]; Lid=[]
skin=mat('skin','#ffcdb0',.45,.08,.3,.02,90); hairm=mat('hair','#2b1d24',.42,.25,0,.2,30); knit=mat('knit','#d99a1e',.85,0,0,.55,75,noise=.25); white=mat('white','#f3f0ea',.12,1); iris=mat('iris','#6b3a18',.25,1,noise=.5,scale=25); black=mat('black','#050407',.12,1); lip=mat('lip','#b65a4c',.45,.2); frame=mat('frame','#15131a',.2,.8); collar=mat('collar','#eee6d8',.8,0,0,.3,60)
# ---- Hannah
H=empty((-.28,0,0),rot=(0,0,.1)); h=empty((0,0,2.02),H,rot=(.02,-.05,-.16))
blob([('e',(0,.04,.12),(.47,.46,.46)),('e',(0,-.1,-.16),(.37,.33,.3)),('e',(.2,-.24,-.11),(.2,.19,.18)),('e',(-.2,-.24,-.11),(.2,.19,.18)),('e',(0,-.28,-.36),(.13,.11,.09)),('c',[(0,-.4,.06),(0,-.485,-.06)],[.035,.052]),('e',(.47,.04,-.02),(.06,.1,.13),(0,0,.3)),('e',(-.47,.04,-.02),(.06,.1,.13),(0,0,-.3)),('c',[(0,.06,-.3),(0,.08,-.72)],[.15,.17])],skin,h,.013,16)
for s in (-1,1):
    e=empty((s*.185,-.305,.09),h); ball((0,0,0),(.155,.135,.165),white,e); look=Vector((.28,-1,.1)).normalized(); 
    q=empty((0,0,0),e,rot=(.06,0,.2)); ball((0,-.093,0),(.084,.05,.087),iris,q); ball((0,-.119,0),(.04,.026,.042),black,q); ball((.022,-.142,.03),.011,mat('hl','#ffffff',.2,emit=4),q)
    import bmesh
    lid=empty((0,0,0),e); me=sphere_mesh(seg=40,rings=26); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.001],context='VERTS'); bm.to_mesh(me); bm.free()
    o=D.objects.new('lid',me); o.scale=(.166,.146,.176); add(o,lid,skin); Lid.append(lid); Pup.append(q)
    tube([(.166*math.sin(a),-.15*math.cos(a),0) for a in [x*.22 for x in range(-6,7)]],[.004]+[.012]*11+[.004],black,lid)
    tube([(-.13,-.055,-.09),(0,-.115,-.138),(.13,-.055,-.09)],[.006,.009,.006],skin,e)
    tube([(s*.05,-.42,.33),(s*.17,-.425,.365),(s*.3,-.345,.29)],[.021,.027,.012],hairm,h)
    import bmesh
    bpy.ops.mesh.primitive_torus_add(major_radius=.185,minor_radius=.016,major_segments=64,minor_segments=14); o=bpy.context.object; o.parent=h; o.location=(s*.205,-.475,.075); o.rotation_euler=(math.pi/2,0,s*.16); o.data.materials.append(frame); o.data.shade_smooth()
    tube([(s*.385,-.45,.09),(s*.47,-.25,.08),(s*.48,.02,.06)],.013,frame,h)
tube([(-.03,-.5,.09),(0,-.51,.105),(.03,-.5,.09)],.013,frame,h)
MO=ball((0,-.392,-.248),(.05,.03,.034),mat('mouth','#2a0a0c',.5),h); tube([(-.062,-.392,-.238),(-.03,-.424,-.202),(0,-.43,-.206),(.03,-.424,-.202),(.062,-.392,-.238)],[.006,.011,.01,.011,.006],lip,h); tube([(-.06,-.392,-.245),(0,-.425,-.292),(.06,-.392,-.245)],[.006,.014,.006],lip,h)
# 머리카락: 굵은 가닥을 녹여 붙인 단발
P=[('e',(0,.1,.2),(.5,.46,.46))]
for i in range(26):
    a=-.35+i/25*(math.pi+.7); x,y=math.cos(a),math.sin(a); r=random.uniform(.95,1.06); P.append(('c',[(x*.2,.06+y*.2,.6),(x*.47*r,.06+y*.45*r,.32),(x*.53*r,.06+y*.5*r,-.02),(x*.5*r,.05+y*.46*r,-.38-random.random()*.08)],[.08,.085,.08,.03]))
for i in range(9):
    k=i/8-.5; P.append(('c',[(k*.35,-.1,.6),(k*.72,-.37,.47),(k*.86+.03,-.45+abs(k)*.22,.27+random.random()*.05+abs(k)*-.12)],[.075,.07,.024]))
blob(P,hairm,h,.0125,3)
blob([('e',(0,.03,.98),(.42,.29,.44)),('e',(0,.03,.62),(.4,.29,.3)),('c',[(-.34,.02,1.18),(-.56,-.05,.86),(-.4,-.36,.86)],[.17,.15,.12]),('c',[(.34,.02,1.18),(.56,-.05,.86),(.36,-.38,.92)],[.17,.15,.12])],knit,H,.018,8)
tube([(-.17,-.17,1.3),(0,-.26,1.24),(.17,-.17,1.3),(.21,.06,1.34),(0,.22,1.36),(-.21,.06,1.34),(-.17,-.17,1.3)],.062,collar,H)
def hand(at,rot,s):
    g=empty(at,H,rot); Q=[('e',(0,0,.06),(.095,.05,.11))]
    for i,(x,l,b) in enumerate([(-.068,.15,.12),(-.024,.19,.13),(.022,.18,.13),(.065,.14,.12)]): Q.append(('c',[(x,0,.13),(x*1.25,-.015,.13+l*.55),(x*1.3,-.055,.13+l)],[.03,.028,.023]))
    Q.append(('c',[(s*.07,-.02,.03),(s*.135,-.05,.1),(s*.13,-.08,.17)],[.034,.03,.024])); blob(Q,skin,g,.009,4)
hand((-.27,-.45,.92),(.25,.3,.2),1); hand((.24,-.47,.98),(.25,-.3,-.2),-1)
# ---- 웃는 것
pale=mat('pale','#cfd3d6',.22,.7,.25,.03,8,noise=.12,sssr=(.4,.5,.6)); suit=mat('suit','#060608',.7,.05,0,.3,40); gum=mat('gum','#3a0508',.3,.8); tooth=mat('tooth','#e9e2cc',.2,.8,.2); void=mat('void','#010102',.08,1)
T=empty((.55,2.0,0)); k=empty((-.1,-.35,3.02),T,rot=(.2,.3,-.1)); hd=box((0,0,0),(1.02,.86,1.1),pale,k,bev=.27)
def dent(loc,sc,rot=(0,0,0)):
    c=ball(loc,sc,void,k,rot); c.hide_render=True; b=hd.modifiers.new('d','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
hd.data.materials.append(void)
for s in (-1,1):
    dent((s*.235,-.44,.13),(.165,.16,.18)); ball((s*.235,-.33,.13),(.15,.1,.165),void,k); ball((s*.235+.015,-.43,.13),.021,mat('pin','#ffffff',.3,emit=14),k)
    for j in range(4): x=s*.235+(j-1.5)*.065; tube([(x,-.435,-.02),(x+random.uniform(-.015,.015),-.443,-.12),(x+random.uniform(-.02,.02),-.44,-.17-random.random()*.12)],[.009,.007,.002],void,k)
c=[(-.4,-.4,-.1),(-.26,-.455,-.235),(0,-.475,-.31),(.26,-.455,-.235),(.4,-.4,-.1)]
def smile(t): 
    x=-.4+.8*t; return Vector((x,-.42-.03*(1-(x/.4)**2),-.31+.2*(x/.4)**2))
blob([('c',[smile(i/12)+Vector((0,.01,0)) for i in range(13)],[.03]+[.03+.06*math.sin(math.pi*i/12) for i in range(1,12)]+[.03])],gum,k,.012,3)
for i in range(15):
    t=(i+.5)/15; p=smile(t); z=.045+.05*math.sin(math.pi*t); 
    for up in (1,-1): box(p+Vector((0,-.045-.045*math.sin(math.pi*t),up*z*.52)),(.049,.05,z),tooth,k,rot=(0,-(.4*(t-.5)*2.2) ,0),bev=.014)
tube([(0,.05,2.5),(0,-.1,2.62),(-.08,-.25,2.8)],[.16,.13,.15],pale,T)
blob([('e',(0,.12,1.75),(.5,.3,.78)),('c',[(-.42,.05,2.3),(-.85,-.4,1.7),(-.95,-1.0,1.45)],[.17,.13,.1]),('c',[(.42,.05,2.3),(.8,-.2,1.6),(.75,-.7,1.0)],[.17,.13,.1]),('e',(0,.1,.8),(.42,.28,.9))],suit,T,.025,8)
Q=[('e',(-.95,-1.08,1.44),(.09,.13,.07))]
for i in range(4): x=-1.02+i*.05; Q.append(('c',[(x,-1.15,1.45),(x-.02+i*.012,-1.42,1.5),(x+i*.01,-1.62,1.38)],[.034,.026,.012]))
blob(Q,pale,T,.011,3)
# ---- 복도
wood=mat('wood','#5a3a26',.5,.2,0,.4,14,noise=.45); wall=mat('wall','#50605a',.8,0,0,.3,9,noise=.3); floor=mat('floor','#4a2c1b',.32,.5,0,.25,10,noise=.45)
for i in range(13): box((-1.8+i*.3,2,-.03),(.29,10,.06),floor,bev=.01)
for s in (-1,1):
    box((s*1.75,2.5,2.3),(.1,9,4.6),wall,bev=0); box((s*1.68,2.5,.5),(.06,9,1.0),wood,bev=.01); box((s*1.66,2.5,1.03),(.1,9,.08),wood,bev=.02)
    for i in range(6): box((s*1.655,-1+i*1.1,.5),(.05,.08,.9),wood,bev=.015)
box((0,6,2.3),(3.6,.1,4.6),wall,bev=0); box((0,2,4.6),(3.6,10,.1),wood,bev=0)
for i in range(6): box((0,-1+i*1.3,4.45),(3.5,.18,.22),wood,bev=.02)
box((0,5.93,1.5),(1.5,.1,3.0),mat('door','#140b08',.6),bev=.01)
for s in (-1,1): box((s*.82,5.85,1.55),(.16,.2,3.1),wood)
box((0,5.85,3.1),(1.9,.2,.18),wood)
L=[light('AREA',(-2.0,-2.6,3.4),(-.2,0,1.9),150,(.55,.72,1),1.6), light('AREA',(1.6,.9,2.6),(-.2,.1,1.9),75,(1,.16,.07),.7), light('AREA',(.9,-2.6,.8),(-.2,0,1.8),42,(1,.72,.5),1.2)]; SP=light('SPOT',(-1.2,-.2,3.9),(.45,1.6,2.95),170,(.6,.8,1),.3); light('AREA',(1.6,3.4,3.6),(.5,2,2.4),110,(.2,.42,1),.8)
w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.035,.07,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
cam=camera((-.05,-3.9,1.95),(.02,0,2.2),44,2.4,3.5)
# 어깨에 얹히는 손
HD=empty((.42,.05,1.3),None,(0,0,0)); Q=[('c',[(.05,.3,.17),(0,.12,.1)],[.055,.075])]
for i in range(4): x=-.1+i*.062; Q.append(('c',[(x*.6,.1,.11),(x,-.1,.17),(x*1.15,-.26,.1),(x*1.2,-.33,-.03)],[.034,.031,.026,.012]))
blob(Q,pale,HD,.009,3); tube([(.9,1.5,.75),(.4,.9,.5),(.12,.45,.24),(.05,.27,.16)],[.13,.11,.085,.075],suit,HD)
S=lambda t,a,b: max(0,min(1,(t-a)/(b-a)))
E=lambda t,a,b: (lambda x:x*x*(3-2*x))(S(t,a,b))
P0=[l.data.energy for l in L]; SP0=SP.data.energy; OFF=[(1.05,1.12),(1.2,1.36),(2.25,2.32),(2.38,2.62)]
def pose(t):
    dark=any(a<=t<b for a,b in OFF)
    for l,p in zip(L,P0): l.data.energy=0 if dark else p*(1-.12*(math.sin(t*41)>.7))
    where=0 if t<1.3 else 1 if t<2.5 else 2
    T.location=[(1.05,5.0,-.05),(.85,3.4,0),(.55,2.0-.25*E(t,3.2,4.6),0)][where]
    SP.data.energy=0 if dark else [0,SP0*.5,SP0][where]
    SP.rotation_euler=(Vector((T.location.x-.1,T.location.y-.4,2.95))-SP.location).to_track_quat('-Z','Y').to_euler()
    crack=E(t,2.95,3.05)*.55+E(t,3.35,3.43)*.45
    k.rotation_euler=(.2,.05+.42*crack if where==2 else 0,-.1)
    fear=E(t,2.6,3.0); br=math.sin(t*(5+3*fear))*(.006+.006*fear); shake=.006*fear*math.sin(t*57)
    H.location=(-.28+shake,0,br); h.rotation_euler=(.02,-.05-.03*E(t,3.7,4.3),-.16-.1*E(t,3.6,4.2))
    look=-.25*E(t,.5,.62)+.25*E(t,.95,1.03)+.62*E(t,3.3,3.5)
    blink=max(math.exp(-((t-c)/.055)**2) for c in (.8,1.9,3.2))
    for q in Pup: q.rotation_euler=(.06-.05*fear,0,.05+look)
    for l in Lid: l.rotation_euler=(-.84-.1*fear+(1.22+.1*fear)*blink,0,0)
    MO.scale=(.05-.006*fear,.03,.02+.026*fear+.006*math.sin(t*9))
    g=E(t,3.95,4.25); HD.scale=(1,)*3 if t>=3.9 else (0,)*3; HD.location=(.27-.0*g,.1+.75*(1-g),1.32-.25*(1-g)+br); HD.rotation_euler=(.05,0,-.35)
    z=E(t,0,5); cam.location=(-.05+.04*math.sin(t*.9),-3.9+.45*z,1.95+.02*math.sin(t*1.3)); cam.data.dof.focus_distance=3.42-.45*z
out,a,b,step,spp,pct=sys.argv[1],*map(int,sys.argv[2:7]); os.makedirs(out,exist_ok=True); bpy.context.scene.render.use_persistent_data=True
for f in range(a,b,step):
    t0=time.time(); pose(f/24); bpy.context.view_layer.update(); render(os.path.abspath(f'{out}/{f:04d}.jpg'),spp=spp,pct=pct); print('[그림]',f,round(time.time()-t0,1),flush=True)
