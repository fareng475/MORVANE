from core import *
from buildings import *
rnd=random.Random(2026); PI=math.pi; SW=0.12
UP=(0,1,0)

# ================= props =================
def P(name,fn,sub='props'):
    m=Model(name); fn(m,random.Random(hash_(name))); prefab(m,sub); return m
def hash_(s): return sum(ord(c)*(i+1) for i,c in enumerate(s))
def car(paint,burnt=False,van=False):
    def f(m,r):
        p='soot' if burnt else paint; g='black' if burnt else 'glass'
        m.bx(p,-.9,.9,.38,.95,-2.1,2.1)
        if van: m.bx(p,-.9,.9,.95,2.2,-2.1,.9); m.bx(g,-.86,.86,1.45,2.0,.9,.94)
        else:
            m.bx(g,-.82,.82,.95,1.45,-1.1,.8); m.bx(p,-.84,.84,1.45,1.55,-1.0,.6)
            for x in (-.82,.78):
                for z in (-1.1,-.15,.74): m.bx(p,x,x+.04,.95,1.47,z,z+.07)
        for x in (-.86,.86):
            for z in (-1.35,1.35):
                m.cyl('black',(x-.13,.36,z),.36,.26,10,R=rot_z(0)) if False else m.cyl('black',(x+.13,.36,z),.36,.26,10,R=rot_z(PI/2))
                m.cyl('steel_dark',(x+.15,.36,z),.18,.3,8,R=rot_z(PI/2))
        for x in (-.65,.4): m.bx('black' if burnt else 'lamp',x,x+.25,.68,.82,2.1,2.13); m.bx('paint_red',x,x+.25,.68,.82,-2.13,-2.1)
        m.bx('steel_dark',-.92,.92,.34,.52,2.05,2.2); m.bx('steel_dark',-.92,.92,.34,.52,-2.2,-2.05)
        m.solid((0,.7,0),(1.9,1.2,4.3))
        if van: m.solid((0,1.75,-.6),(1.85,.9,3))
    return f
for n,c in [('car_red','paint_red'),('car_blue','paint_blue'),('car_green','paint_green'),('car_white','paint_white')]: P(n,car(c))
P('car_burnt',car('soot',True)); P('van',car('paint_yellow',van=True))
def lamp(bent):
    def f(m,r):
        R=rot_z(.45) if bent else np.eye(3)
        m.cyl('steel_dark',(0,0,0),.11,5,8,.07,R=R)
        top=R@np.array([0,5,0]); m.box('steel_dark',top+R@np.array([0,0,.5]),(.1,.1,1.1),R)
        m.box('black' if bent else 'lamp',top+R@np.array([0,-.12,.95]),(.3,.16,.45),R)
        m.solid((0,1.5,0),(.25,3,.25))
    return f
P('lamp_post',lamp(False)); P('lamp_bent',lamp(True))
def pole(m,r):
    m.cyl('wood_dark',(0,0,0),.16,7.5,8,.12); m.bx('wood_dark',-.9,.9,7.0,7.14,-.07,.07)
    for x in (-.8,0,.8): m.cyl('black',(x,7.14,0),.05,.16,6)
    m.solid((0,2,0),(.3,4,.3))
P('power_pole',pole)
def bench(m,r):
    for z in (-.18,.02,.22): m.bx('wood',-.9,.9,.45,.5,z-.08,z+.08)
    for y in (.65,.85): m.bx('wood',-.9,.9,y,y+.14,-.34,-.28)
    for x in (-.8,.72): m.bx('steel_dark',x,x+.08,0,.45,-.3,.3); m.bx('steel_dark',x,x+.08,.45,1.0,-.36,-.3)
    m.solid((0,.3,0),(1.8,.6,.65))
P('bench',bench)
def bin_(m,r): m.cyl('paint_green',(0,0,0),.3,.9,10,.36); m.cyl('steel_dark',(0,.9,0),.38,.1,10); m.solid((0,.5,0),(.65,1,.65))
P('bin',bin_)
def mailbox(m,r): m.cyl('steel_dark',(0,0,0),.07,.8,6); m.bx('paint_red',-.28,.28,.8,1.45,-.22,.22); m.bx('black',-.18,.18,1.25,1.3,.22,.23); m.solid((0,.7,0),(.55,1.4,.45))
P('mailbox',mailbox)
def dumpster(m,r):
    m.bx('paint_blue',-1,1,.2,1.3,-.6,.6); m.box('steel_dark',(0,1.42,-.2),(2.05,.08,1.0),rot_x(-.3))
    for x in (-.85,.7): m.bx('black',x,x+.15,0,.2,-.5,.5)
    m.solid((0,.7,0),(2,1.4,1.2))
P('dumpster',dumpster)
def sign(kind):
    def f(m,r):
        tilt=rot_z(r.uniform(-.12,.12))
        m.cyl('metal',(0,0,0),.05,2.6,6,R=tilt); c=tilt@np.array([0,2.7,0])
        if kind=='stop': m.cyl('paint_red',c,.4,.05,8,R=rot_x(PI/2)); m.box('paint_white',c+(0,0,.07),(.45,.12,.02))
        else:
            m.box('paint_blue',c,(1.3,.45,.05),tilt)
            for i in range(6): m.box('paint_white',c+tilt@np.array([-.45+i*.18,0,.04]),(.1,.18,.01),tilt)
        m.solid((0,1.3,0),(.14,2.6,.14))
    return f
P('sign_stop',sign('stop')); P('sign_street',sign('dir'))
def barricade(m,r):
    for x in (-1.1,1.1):
        for s in (-1,1): m.box('wood_dark',(x,.5,s*.22),(.1,1.1,.1),rot_x(-s*.4))
    for y in (.6,.95): 
        for i in range(8): m.bx('paint_red' if i%2 else 'paint_white',-1.4+i*.35,-1.05+i*.35,y,y+.2,-.05,.05)
    m.solid((0,.6,0),(2.8,1.2,.5))
P('barricade',barricade)
def sandbags(m,r):
    for row in range(4):
        for i in range(7-row%2):
            m.blob('sand',(-1.5+i*.5+(row%2)*.25,.13+row*.23,r.uniform(-.04,.04)),(.29,.14,.24),r,.08,6,4)
    m.solid((0,.5,0),(3.4,1.0,.45))
P('sandbags',sandbags)
def spikes(m,r):
    m.box('wood_dark',(0,.55,0),(3,.2,.2))
    for i in range(7):
        x=-1.35+i*.45
        for s in (-1,1): m.cyl('wood',(x,.55-.55,s*.55),.08,1.55,5,.0,R=rot_x(-s*.75))
    m.solid((0,.5,0),(3,1,1.0))
P('spikes',spikes)
def barrel(m,r): m.cyl('metal_rust',(0,0,0),.34,.95,10); m.cyl('steel_dark',(0,.3,0),.355,.05,10); m.cyl('steel_dark',(0,.65,0),.355,.05,10); m.solid((0,.48,0),(.62,.95,.62))
P('barrel',barrel)
def crate(m,r):
    m.bx('wood',-.45,.45,0,.9,-.45,.45)
    for y in (0,.82):
        for s in (-.47,.39): m.bx('wood_dark',-.47,.47,y,y+.08,s,s+.08); m.bx('wood_dark',s,s+.08,y,y+.08,-.39,.39)
    m.solid((0,.45,0),(.94,.9,.94))
P('crate',crate)
def plank(m,r): m.bx('wood',-1.4,1.4,-.1,0,-.55,.55,col=True)
P('plank_bridge',plank)
for k,mats in enumerate([['brick_red','concrete','wood_dark'],['brick_brown','brick_grey','metal_rust'],['concrete','plaster_grey','soot']]):
    P(f'rubble_{k}',lambda m,r:rubble(m,0,0,1.7,0,r,mats,45))
def brokenwall(m,r):
    for i in range(8):
        h=max(.4,2.6-abs(i-1)*.35+r.uniform(-.3,.3)); m.bx('brick_red',-2+i*.5,-1.5+i*.5,0,h,-.15,.15,col=True)
    rubble(m,.8,.6,1.0,0,r,['brick_red','concrete'],18,False)
P('broken_wall',brokenwall)
def fence(m,r):
    for i in range(15): 
        x=-1.5+i*.214; m.box('wood',(x,.9+r.uniform(-.08,.08),0),(.17,1.8,.05),rot_z(r.uniform(-.04,.04)))
    for y in (.4,1.4): m.bx('wood_dark',-1.6,1.6,y,y+.1,-.09,-.03)
    m.solid((0,.9,0),(3.2,1.8,.15))
P('fence',fence)
def stall(m,r):
    m.bx('wood',-1.3,1.3,.85,.95,-.6,.6)
    for x in (-1.25,1.18):
        for z in (-.55,.48): m.bx('wood_dark',x,x+.07,0,2.3,z,z+.07)
    for i in range(6):
        x=-1.45+i*.483; m.quad('cloth_red' if i%2 else 'paint_white',(x,2.5,-.75),(x+.483,2.5,-.75),(x+.483,2.15,.9),(x,2.15,.9),UP)
    for i in range(14): m.blob(r.choice(['flower_red','flower_yellow','paint_green']),(r.uniform(-1.1,1.1),1.03,r.uniform(-.45,.45)),(.1,.1,.1),r,.1,5,3)
    m.solid((0,.5,0),(2.6,1,1.2))
P('market_stall',stall)
def fountain(m,r):
    for i in range(16):
        a=i*PI/8
        if i==3: continue
        m.box('concrete',(math.cos(a)*4,.35,math.sin(a)*4),(.45,.7,1.65),rot_y(-a),col=True)
    m.cyl('water',(0,0,0),3.9,.18,24); m.cyl('concrete',(0,0,0),1.2,1.4,8); m.cyl('concrete',(0,1.4,0),1.8,.25,12); m.cyl('rock',(0,1.65,0),.7,1.3,8)
    # broken guardian statue
    m.bx('rock',-.45,-.1,2.95,4.0,-.2,.2); m.bx('rock',.1,.45,2.95,4.0,-.2,.2); m.box('rock',(0,4.55,0),(1.0,1.2,.55),rot_z(.06))
    m.box('rock',(.75,4.8,0),(.28,1.1,.28),rot_z(-.7)); m.box('rock',(1.6,.4,3.0),(.6,.55,.55),rot_y(.6)@rot_z(.4))
    m.solid((0,1.7,0),(2.2,3.4,2.2))
P('fountain',fountain)
def manhole(m,r): m.cyl('steel_dark',(0,0,0),.45,.012,14); m.cyl('black',(0,.012,0),.3,.003,12)
P('manhole',manhole)
def campfire(m,r):
    for i in range(7): a=i*.9; m.box('soot',(math.cos(a)*.25,.15,math.sin(a)*.25),(.9,.14,.14),rot_y(-a)@rot_z(.3))
    for i in range(6): m.cyl('ember',(r.uniform(-.4,.4),0,r.uniform(-.4,.4)),.13,r.uniform(.35,.9),5,0)
P('fire',campfire)

# ================= nature =================
def tree(kind,v):
    def f(m,r):
        if kind=='oak':
            h=r.uniform(2.6,3.4); m.cyl('bark',(0,0,0),.28,h,7,.17)
            for i in range(5):
                a=i*1.3; c=(math.cos(a)*1.1*(i>0),h+.7+r.uniform(-.3,.9),math.sin(a)*1.1*(i>0))
                m.blob('leaves' if v==0 else 'leaves_autumn',c,(1.45,1.15,1.45),r,.3)
                m.box('bark',(c[0]*.5,h-.1,c[2]*.5),(.1,1.6,.1),rot_y(-a)@rot_z(-.7*(i>0)))
        elif kind=='pine':
            m.cyl('bark',(0,0,0),.22,2,7,.14)
            for i in range(4): m.cyl('leaves_dark',(0,1.3+i*1.05,0),1.8-i*.35,1.8,9,0)
        elif kind=='poplar':
            m.cyl('bark',(0,0,0),.2,2,7,.13); m.blob('leaves',(0,4.2,0),(1.0,2.8,1.0),r,.2,8,7)
        else:
            m.cyl('bark',(0,0,0),.24,3.5,7,.1)
            for i in range(7):
                a=i*2.4; y=1.6+i*.3; R=rot_y(a)@rot_z(.9)
                m.cyl('bark',(0,y,0),.07,r.uniform(.9,1.8),5,.01,R=R)
        m.solid((0,1.5,0),(.45,3,.45))
    return f
TREES=['oak_a','oak_b','pine_a','pine_b','poplar','dead']
for n in TREES: P('tree_'+n,tree(n.split('_')[0],0 if n.endswith('a') else 1),'nature')
def bush(m,r):
    for i in range(4): m.blob('leaves' if i%2 else 'leaves_dark',(r.uniform(-.4,.4),.35,r.uniform(-.4,.4)),(.55,.45,.55),r,.3,6,4)
P('bush',bush,'nature')
def rock(m,r): m.blob('rock',(0,.3,0),(.9,.65,.75),r,.3); m.solid((0,.3,0),(1.3,.9,1.1))
P('rock',rock,'nature')
def grass(m,r):
    for i in range(9):
        a=r.uniform(0,6.3); x,z=r.uniform(-.25,.25),r.uniform(-.25,.25); h=r.uniform(.15,.38); dx,dz=math.cos(a)*.045,math.sin(a)*.045
        m.tri('grass',[(x-dx,0,z-dz),(x+dx,0,z+dz),(x+dz,h,z-dx)])
P('grass_tuft',grass,'nature')
def flowers(m,r):
    grass(m,r)
    for i in range(7):
        x,z=r.uniform(-.3,.3),r.uniform(-.3,.3); c=r.choice(['flower_red','flower_yellow','paint_white'])
        m.bx('grass',x-.008,x+.008,0,.24,z-.008,z+.008); m.bx(c,x-.045,x+.045,.23,.29,z-.045,z+.045)
P('flowers',flowers,'nature')
def debris(m,r):
    for i in range(6): m.box(r.choice(['brick_red','concrete','wood_dark']),(r.uniform(-.6,.6),.035,r.uniform(-.6,.6)),(r.uniform(.08,.28),.07,r.uniform(.06,.16)),rot_y(r.uniform(0,3)))
P('debris',debris,'nature')

# ================= ground =================
chunks={}
def G(x,z):
    k=(int((x+92)//46),int((z+92)//46))
    if k not in chunks: chunks[k]=Model(f'ground_{k[0]}_{k[1]}')
    return chunks[k]
def surf(mat_,x0,x1,z0,z1,y):
    xs=np.linspace(x0,x1,max(1,int(math.ceil((x1-x0)/23)))+1); zs=np.linspace(z0,z1,max(1,int(math.ceil((z1-z0)/23)))+1)
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):
            G((a+b)/2,(c+d)/2).quad(mat_,(a,y,c),(b,y,c),(b,y,d),(a,y,d),UP)
surf('dirt',-92,92,-92,92,-.03)
# roads  (x0,x1,z0,z1)
ROADS=[(-92,-18,-5,5),(18,92,-5,5),(-5,5,18,92),(-5,5,-55.5,-18),
       (-55.5,-48.5,-55.5,-5),(-55.5,-48.5,5,55.5),(48.5,55.5,-55.5,-5),(48.5,55.5,5,55.5),
       (-48.5,-5,-55.5,-48.5),(5,48.5,-55.5,-48.5),(-48.5,-5,48.5,55.5),(5,48.5,48.5,55.5)]
for r_ in ROADS: surf('asphalt',*r_,0)
surf('cobble',-18,18,-18,18,0.001)
BLOCKS=[]  # (x0,x1,z0,z1,interior,edges)
def block(sx,sz,x0,x1,z0,z1,mt,edges):
    X=sorted((sx*x0,sx*x1)); Z=sorted((sz*z0,sz*z1))
    e=set()
    for k in edges:
        if k in ('x0','x1'): e.add(k if sx>0 else {'x0':'x1','x1':'x0'}[k])
        else: e.add(k if sz>0 else {'z0':'z1','z1':'z0'}[k])
    BLOCKS.append((*X,*Z,mt,e))
MT={(1,-1):'sidewalk',(-1,-1):'grass',(-1,1):'concrete',(1,1):'dirt'}
for (sx,sz),mt in MT.items():
    block(sx,sz,5,18,18,48.5,mt,['x0','z0','z1'])
    block(sx,sz,18,48.5,5,48.5,mt,['x0','x1','z0','z1'])
    block(sx,sz,55.5,92,5,55.5,mt,['x0','z0'])
    block(sx,sz,55.5,92,55.5,92,'grass',[])
    block(sx,sz,5,55.5,55.5,92,mt if sz>0 else 'grass',['z0','x0'])
block(1,-1,0,5,55.5,92,'cobble',['z0'])   # town hall forecourt
block(-1,-1,0,5,55.5,92,'cobble',['z0'])
for x0,x1,z0,z1,mt,e in BLOCKS:
    surf(mt,x0,x1,z0,z1,SW)
    G((x0+x1)/2,(z0+z1)/2).solid(((x0+x1)/2,SW/2-.01,(z0+z1)/2),(x1-x0,SW+.02,z1-z0))
    for k in e:
        if k[0]=='x':
            a,b=(x0,x0+2.5) if k=='x0' else (x1-2.5,x1); surf('sidewalk',a,b,z0,z1,SW+.004)
            ex=x0 if k=='x0' else x1; o=-1 if k=='x0' else 1
            for c in np.arange(z0,z1,6.0):
                g=G(ex,c+3); zz=min(c+6,z1)
                g.bx('concrete',ex-.1,ex+.1,0,SW+.02,c,zz-.04)
                surf('soot',*sorted((ex+o*.1,ex+o*.32)),c,zz,.004)
        else:
            a,b=(z0,z0+2.5) if k=='z0' else (z1-2.5,z1); surf('sidewalk',x0,x1,a,b,SW+.006)
            ez=z0 if k=='z0' else z1; o=-1 if k=='z0' else 1
            for c in np.arange(x0,x1,6.0):
                g=G(c+3,ez); xx=min(c+6,x1)
                g.bx('concrete',c,xx-.04,0,SW+.022,ez-.1,ez+.1)
                surf('soot',c,xx,*sorted((ez+o*.1,ez+o*.32)),.005)
G(0,0).solid((0,-.5,0),(190,1,190))
# markings
for x0,x1,z0,z1 in ROADS:
    horiz=(x1-x0)>(z1-z0)
    L0,L1=(x0,x1) if horiz else (z0,z1); c=(z0+z1)/2 if horiz else (x0+x1)/2
    for a in np.arange(L0+3,L1-3,4.0):
        if horiz: surf('paint_yellow' if abs(c)<1 else 'paint_white',a,a+2,c-.08,c+.08,.008)
        else: surf('paint_yellow' if abs(c)<1 else 'paint_white',c-.08,c+.08,a,a+2,.008)
def crosswalk(cx,cz,along_x,w):
    for i in np.arange(-w/2+.4,w/2-.4,1.0):
        if along_x: surf('paint_white',cx+i,cx+i+.5,cz-1.3,cz+1.3,.01)
        else: surf('paint_white',cx-1.3,cx+1.3,cz+i,cz+i+.5,.01)
for s in (-1,1):
    crosswalk(s*20,0,False,10); crosswalk(0,s*20,True,10); crosswalk(s*45,0,False,10); crosswalk(0,s*45.5,True,10); crosswalk(s*59,0,False,10)
# cracks, scorch, craters
for i in range(260):
    x0,x1,z0,z1=rnd.choice(ROADS); x,z=rnd.uniform(x0+.5,x1-.5),rnd.uniform(z0+.5,z1-.5)
    g=G(x,z); R=rot_y(rnd.uniform(0,6))
    for k in range(3): g.box('black',np.array([x,.004+i*1e-6,z])+R@np.array([k*.45,0,rnd.uniform(-.15,.15)]),(.55,.004,.035),R@rot_y(rnd.uniform(-.7,.7)))
def disc(g,mat_,x,y,z,r,n=11):
    pts=[(x+math.cos(a)*r*rnd.uniform(.6,1.2),y,z+math.sin(a)*r*rnd.uniform(.6,1.2)) for a in np.linspace(0,2*PI,n,endpoint=False)]
    for i in range(n): g.tri(mat_,[(x,y,z),pts[i],pts[(i+1)%n]],UP)
CRATERS=[(8,9,2.6),(-30,1.5,2.0),(1.5,33,2.2),(51,-28,1.8),(33,-1,1.5),(-52,30,1.7),(27,52,2.4),(-9,-10,1.4)]
for x,z,r in CRATERS:
    g=G(x,z); disc(g,'dirt',x,.012,z,r*1.25); disc(g,'soot',x,.018,z,r*.7)
    for i in range(16):
        a=i*PI/8; p=(x+math.cos(a)*r,.03,z+math.sin(a)*r)
        g.box(rnd.choice(['rock','concrete','dirt']),p,(rnd.uniform(.3,.8),rnd.uniform(.1,.28),rnd.uniform(.25,.5)),rot_y(-a)@rot_z(rnd.uniform(-.5,.5)))
for x,z in [(-20,2),(14,-4),(48,3),(-3,60),(22,16),(52,-10),(-33,-52),(3,-30)]: disc(G(x,z),'soot',x,.011,z,rnd.uniform(1.5,3))

# ================= placement =================
INST=[]; FOOT=[]
def put(scene,sub,x,z,rot=0,y=None,R=None,dist=None,group='Props'):
    if y is None:
        y=SW if any(b[0]<=x<=b[1] and b[2]<=z<=b[3] for b in BLOCKS) else 0
    INST.append((group,scene,sub,(x,y,z),rot_y(rot) if R is None else R,dist))
def bfoot(x,z,w,d,rot):
    if abs(math.sin(rot))>.5: w,d=d,w
    FOOT.append((x-w/2,x+w/2,z-d/2,z+d/2))
def free(x,z,pad=1.0,roads=True):
    if any(a-pad<x<b+pad and c-pad<z<d+pad for a,b,c,d in FOOT): return False
    if roads and any(a-pad<x<b+pad and c-pad<z<d+pad for a,b,c,d in ROADS): return False
    if roads and abs(x)<18+pad and abs(z)<18+pad: return False
    return abs(x)<89 and abs(z)<89
def B(name,x,z,rot,w,d,floors,wm,**k):
    building(name,w,d,floors,wm,seed=hash_(name)%9973,**k)
    put(name,'buildings',x,z,rot,y=SW,group='Buildings'); bfoot(x,z,w,d,rot)
S=0; E=PI/2; N=PI; W=-PI/2
# ---- NE: market / commercial
B('ne_shop_bakery',26.5,-13,S,11,10,2,'plaster_cream',enter=True,shop=True,roof_access=True,roof_gap=('r',3.9))
B('ne_apartments',39.5,-13,S,12,10,2,'brick_red',enter=True,balc=True,roof_access=True,roof_gap=('l',3.9))
put('plank_bridge','props',32.75,-9.1,y=2*FH+SW)
B('ne_shop_tailor',13,-26.5,W,11,10,3,'plaster_blue',enter=True,shop=True,awning='cloth_blue')
B('ne_offices',13,-39.5,W,12,10,4,'brick_grey')
B('ne_house_green',26,-41,N,10,10,2,'plaster_green',roof='gable')
B('ne_tower',40,-41,N,10,10,5,'brick_brown',balc=False,trim='plaster_white')
B('ne_hardware',41,-26,E,9,10,2,'plaster_terra',shop=True)
# ---- NW: residential
B('nw_house_yellow',-26.5,-13,S,10,10,2,'plaster_yellow',roof='gable',enter=True)
B('nw_flats_brick',-39.5,-13,S,11,10,3,'brick_red',balc=True)
B('nw_house_white',-13,-26.5,E,10,9,2,'plaster_white',roof='gable')
B('nw_flats_blue',-13,-39.5,E,11,10,3,'plaster_blue',balc=True)
B('nw_cottage',-26,-41,N,9,9,1,'brick_brown',roof='gable',enter=True)
B('nw_townhouse',-39,-41,N,9,10,3,'plaster_terra',roof='gable')
B('nw_house_cream',-41,-26,W,10,9,2,'plaster_cream',roof='gable',enter=True)
# ---- SW: industrial / mixed
B('sw_depot_shop',-26.5,13,N,11,10,2,'brick_grey',shop=True,awning='cloth_blue')
B('sw_flats',-39.5,13,N,11,10,4,'plaster_grey',balc=True)
B('sw_workshop',-13,26.5,E,11,10,2,'brick_brown',enter=True,roof_access=True,side_door='l')
B('sw_offices',-13,39.5,E,10,10,3,'brick_red')
B('sw_ruined_flats',-26,41,S,10,10,3,'plaster_grey',ruin=.5,enter=True)
B('sw_storage',-39.5,41,S,10,10,1,'brick_grey')
B('sw_garage',-41,26,W,10,10,1,'plaster_grey',shop=True)
# ---- SE: abandoned / destroyed
B('se_ruin_inn',26.5,13,N,11,10,3,'plaster_terra',ruin=.55,enter=True)
B('se_ruin_shop',39.5,13,N,11,10,2,'brick_red',ruin=.4,enter=True,breach=True,shop=True)
B('se_abandoned_house',13,26.5,W,10,9,2,'plaster_yellow',roof='gable',enter=True,breach=True)
B('se_burnt_block',13,39.5,W,11,10,3,'brick_brown',ruin=.35)
B('se_old_flats',26,41,S,10,10,3,'plaster_cream',balc=True)
B('se_ruin_corner',40,41,S,10,10,2,'brick_grey',ruin=.65)
B('se_clinic',41,26,E,11,10,2,'plaster_white',enter=True,roof_access=True,breach=True)
# ---- town hall (north vista)
townhall(); put('town_hall','buildings',0,-70,0,y=SW,group='Buildings'); bfoot(0,-69,22,17,0)
# ---- outer ring
def outer(n,x,z,rot,i,ruin=0.0):
    wms=['brick_red','plaster_cream','brick_brown','plaster_blue','brick_grey','plaster_terra','plaster_green','plaster_yellow']
    B(n,x,z,rot,rnd.choice([9,10,11,12]),rnd.choice([9,10]),rnd.choice([1,2,2,3,4]),wms[i%8],
      roof=rnd.choice(['gable','flat']),ruin=ruin,balc=(i%3==0 and not ruin))
for i,x in enumerate((-42,-25,25,42)): outer(f'north_{i}',x,-64,S,i+1,.45 if i==2 else 0)
for i,z in enumerate((-40,-22)): outer(f'west_{i}',-64,z,E,i+3)
for i,z in enumerate((-42,-27,-13)): outer(f'east_{i}',64,z,W,i+5)
for i,z in enumerate((14,30,45)): outer(f'eastsouth_{i}',64,z,W,i+2,.5 if i<2 else 0)
for i,x in enumerate((15,31,45)): outer(f'south_{i}',x,64,N,i+4,.5 if i==0 else 0)
for n,x,z,rot,w,d in [('warehouse_a',-67,20,E,14,12),('warehouse_b',-67,39,E,16,12),('warehouse_c',-20,67,N,15,12),('warehouse_d',-40,67,N,13,11)]:
    warehouse(n,w,d,hash_(n),'brick_grey' if n[-1] in 'ac' else 'metal_rust'); put(n,'buildings',x,z,rot,y=SW,group='Buildings'); bfoot(x,z,w,d,rot)

# ---- square
put('fountain','props',0,0,y=0,group='Props')
for x,z,r_ in [(-9,7,.8),(9,-7,-2.3),(-7,-9,.6),(7,10,-2.5)]: put('bench','props',x,z,math.atan2(-x,-z),y=0)
for x,z,r_ in [(-14,-13,0),(-14,-8.5,0),(12,13,N),(-13,12,E)]: put('market_stall','props',x,z,r_+rnd.uniform(-.2,.2),y=0)
put('market_stall','props',9,14.5,0,R=rot_z(1.35)@rot_y(.4),y=.9)
for x in (-16,16):
    for z in (-16,16): put('lamp_post','props',x,z,math.atan2(-x,-z),y=0)
for x,z,r_ in [(15,-2.8,E),(15,2.8,E),(-15,2.5,E+.2),(-2,16,0),(3,-16,.2)]: put('sandbags','props',x,z,r_,y=0)
for x,z,r_ in [(17,0,E),(-17,-2,E-.3),(1,17.5,.15),(-3,-17,0)]: put('spikes','props',x,z,r_,y=0)
for p in [(13,4),(-12,-3),(4,13),(12,-11)]: put('crate','props',*p,rnd.random(),y=0)
for p in [(13.8,5),(-11,-3.5),(12.8,-12)]: put('barrel','props',*p,y=0)
# ---- vehicles
cars=['car_red','car_blue','car_green','car_white','car_burnt','van']
for x,z,r_ in [(27,3.6,E),(38,3.6,E),(-31,-3.6,-E),(-44,-3.6,-E),(3.6,27,0),(-3.6,-34,N),(50,20,0),(-50,-20,N),(-50,38,N),(30,-50,E),(-20,50,E),(64,3.6,E),(-3.6,62,N),(53.8,36,0)]:
    put(rnd.choice(cars[:4]+['van']),'props',x,z,r_+rnd.uniform(-.06,.06),y=0)
for x,z,r_ in [(22,-1,.9),(-23,1,2.2),(-1,29,.5),(2,-40,1.9),(51,-3,.3),(-51,4,1.2),(10,51,2.6),(-36,-51,.4),(12,-9,.7)]:
    put(rnd.choice(['car_burnt','car_burnt','car_red','car_blue']),'props',x,z,r_,y=0)
for x,z,r_ in [(58,-1.5,.6),(-1,44,2.0),(-40,1,1.3),(50,44,.2)]: put('car_white' if x>0 else 'car_green','props',x,z,0,R=rot_y(r_)@rot_z(N),y=1.55)
put('van','props',-24,-2,0,R=rot_y(1.1)@rot_z(E),y=.95)
# ---- exits blocked
for x,z,r_ in [(84,0,E),(-84,0,E),(0,84,0)]:
    ax=np.array([math.cos(r_),0,-math.sin(r_)])
    for o in (-6,-3,0,3,6): put('barricade' if o%2 else 'sandbags','props',x+ax[0]*o,z+ax[2]*o,r_+rnd.uniform(-.15,.15))
    n_=np.array([x,0,z])/84
    for o in (-3,3): put('car_burnt','props',x+n_[0]*3+ax[0]*o,z+n_[2]*3+ax[2]*o,r_+rnd.uniform(-.5,.5))
    put('van','props',x+n_[0]*5.5,z+n_[2]*5.5,r_)
    for o in (-5,0,5): put(f'rubble_{rnd.randint(0,2)}','props',x+n_[0]*2+ax[0]*o,z+n_[2]*2+ax[2]*o,rnd.random()*6)
# ---- lamps, poles, signs, furniture
for a in range(-78,80,13):
    if abs(a)<21: continue
    put('lamp_bent' if rnd.random()<.18 else 'lamp_post','props',a,-6,0); 
    if a<52: put('lamp_post','props',-6,a,E)
for a in range(-40,41,16):
    for s in (-1,1):
        put('lamp_post','props',a,s*56.3,N if s>0 else 0); put('lamp_post','props',s*56.3,a+5,W if s>0 else E)
def wire(a,b):
    a,b=np.array(a,float),np.array(b,float); pts=[a+(b-a)*t-np.array([0,math.sin(PI*t)*.45,0]) for t in np.linspace(0,1,7)]
    for p,q in zip(pts,pts[1:]):
        v=q-p; L=np.linalg.norm(v); z=v/L; x=np.cross((0,1,0),z); x/=np.linalg.norm(x); y=np.cross(z,x)
        G(*((p+q)/2)[[0,2]]).box('black',(p+q)/2,(.025,.025,L),np.column_stack([x,y,z]))
for line,axis in [(6.2,'x'),(47.2,'z'),(-47.2,'z')]:
    pos=[a for a in (-80,-64,-47,-32,-19,19,32,47,64,80) if axis=='x' or abs(a)<60]
    for a in pos:
        if axis=='x': put('power_pole','props',a,line,E)
        else: put('power_pole','props',line,a,0)
    for i,(a,b) in enumerate(zip(pos,pos[1:])):
        if i==2 and axis=='x': continue
        for o in (-.8,0,.8):
            if axis=='x': wire((a,7.4,line+o),(b,7.4,line+o))
            else: wire((line+o,7.4,a),(line+o,7.4,b))
for p,r_ in [((6.5,-21),0),((-6.5,21),N),((47,6.8),W),((-47,-6.8),E)]: put('sign_stop','props',*p,r_)
for p in [(6.5,21),(-6.5,-21),(21,6.8),(-21,-6.8),(57,6.5),(-57,-6.5),(6.5,-47),(6.5,56.6)]: put('sign_street','props',*p,rnd.uniform(-.4,.4))
for x,z,r_ in [(30,-6.6,0),(-33,-6.6,0),(6.3,30,E),(-6.3,-30,-E),(43,6.6,N)]: put('bench','props',x,z,r_)
for p in [(23,-6.6),(36,-6.6),(-22,6.6),(-6.4,34),(6.4,-38),(46.8,-20),(-46.8,20)]: put('bin','props',*p)
for p in [(20.5,-6.7),(-20.5,-6.7),(6.6,42),(-46.8,-40)]: put('mailbox','props',*p)
for p in [(0,-25),(-30,2),(30,-2),(2,38),(52,20),(-52,-20),(20,52),(-20,-52)]: put('manhole','props',*p,y=.008)
# ---- alleys & courtyards
def yard(name,x,z,r_=0,**k): put(name,'props',x,z,r_,**k)
for sx in (-1,1):
    for sz in (-1,1):
        yard('dumpster',sx*20,sz*33,E); yard('dumpster',sx*34,sz*21,.2)
        for i in range(5): yard(rnd.choice(['crate','barrel','bin','crate']),sx*rnd.uniform(20,23),sz*rnd.uniform(21,30),rnd.random()*3)
        for i in range(3): yard(f'rubble_{rnd.randint(0,2)}',sx*rnd.uniform(24,34),sz*rnd.uniform(22,34),rnd.random()*6) if sz>0 else None
# dead-ends & secret gaps (fences with one missing panel)
for x,z0 in [(-33.2,-18),(-33.2,18)]:
    pass
for z in (-34.5,34.5):
    for x in (-34,-30.8,-24.4,-21.2): yard('fence',x,z)
for x in (21.5,24.7,31.1,34.3): yard('fence',x,20)
yard('broken_wall',33,-19,.0); yard('broken_wall',19.5,-35,E); yard('broken_wall',-35,-22,E)
for x,z,r_ in [(-60,8,E),(-60,52,E),(-76,30,E),(-30,77,0),(72,22,E),(58,54,0),(36,35,E)]: yard('broken_wall',x,z,r_)
for x in np.arange(-78,-57,3.2): yard('fence',float(x),50.5)
# barricade lines, fires
for x,z,r_ in [(44,-1.5,E),(-42,2.5,E),(-2,23.5,0),(2.5,-23.5,0),(50,30,0),(-52,-34,.3),(34,52,E),(-6,-52,E)]: yard('barricade',x,z,r_)
for x,z,r_ in [(-14,-52,E),(0,-58,0),(-3,-59,.15),(3.6,-58.5,-.2),(62,-3,E)]: yard('sandbags',x,z,r_)
for x,z in [(9,-60),(-9,-60),(41,-7),(5,48)]: yard('spikes',x,z,rnd.random())
for i in range(55):
    for t in range(30):
        x0,x1,z0,z1=rnd.choice(ROADS); side=rnd.choice([0,1])
        x=rnd.uniform(x0,x1) if x1-x0>z1-z0 else (x0+.6 if side else x1-.6)
        z=rnd.uniform(z0,z1) if x1-x0<=z1-z0 else (z0+.6 if side else z1-.6)
        if abs(x)<86 and abs(z)<86 and (abs(x)>7 or abs(z)>7): break
    put(f'rubble_{i%3}','props',x,z,rnd.random()*6,y=-.12,dist=90)
FIRES=[(22,-1,0),(-23,1,0),(2,-40,0),(10,51,0),(26.5,16.5,.02),(12,39.5,.02),(8,9,0),(40,35,.12)]
for x,z,y in FIRES: put('fire','props',x+1.4,z+1.0,y=y)
# ---- vegetation
def tree_at(x,z,kinds,pad=1.6,dist=110):
    if free(x,z,pad): put('tree_'+rnd.choice(kinds),'nature',x,z,rnd.random()*6,dist=dist,group='Nature'); return True
# park & dense groves
for cx,cz,r_,n,k in [(-74,-74,17,55,['pine_a','pine_b','pine_a','oak_a']),(74,-74,16,40,['oak_a','oak_b','poplar','pine_a']),
    (74,73,17,45,['oak_b','dead','dead','pine_b']),(-74,73,15,30,['dead','pine_a','oak_b']),(-27,-27,7,9,['oak_a','poplar','oak_b']),(27,27,8,7,['dead','oak_b'])]:
    c=0
    for t in range(n*15):
        if c>=n: break
        a=rnd.uniform(0,6.3); d=r_*math.sqrt(rnd.random()); c+=bool(tree_at(cx+math.cos(a)*d,cz+math.sin(a)*d,k,1.2))
for a in range(-44,46,11):
    tree_at(a,57.6,['poplar','oak_a'],.3); tree_at(a,-57.6,['poplar','oak_a'],.3); tree_at(-57.6,a,['oak_a','dead'],.3)
for x in (-15.5,15.5):
    for z in (-7,7): put('tree_oak_a' if z<0 else 'tree_dead','nature',x,z,x+z,y=0,group='Nature')
for i in range(170): tree_at(rnd.uniform(-89,89),rnd.uniform(-89,89),['oak_a','pine_a','pine_b','dead','oak_b'],2.5)
for i in range(330):
    x,z=rnd.uniform(-89,89),rnd.uniform(-89,89)
    if free(x,z,.9): put('bush' if i%6 else 'rock','nature',x,z,rnd.random()*6,dist=60,group='Nature')
# ---- multimesh scatter
SC={'grass_tuft':[],'flowers':[],'debris':[]}
def inb(x,z):
    for b in BLOCKS:
        if b[0]<=x<=b[1] and b[2]<=z<=b[3]: return b
for i in range(9000):
    x,z=rnd.uniform(-90,90),rnd.uniform(-90,90); b=inb(x,z)
    if b and b[4] in('grass','dirt') and free(x,z,.4) and (b[4]=='grass' or rnd.random()<.3):
        SC['grass_tuft' if rnd.random()<.9 else 'flowers'].append([round(x,2),SW,round(z,2),round(rnd.uniform(0,6.3),2),round(rnd.uniform(.7,1.3),2)])
for i in range(1500):
    x,z=rnd.uniform(-70,70),rnd.uniform(-70,70)
    if free(x,z,.3,roads=False):
        SC['debris'].append([round(x,2),SW if inb(x,z) else 0,round(z,2),round(rnd.uniform(0,6.3),2),round(rnd.uniform(.6,1.2),2)])
# planters in square corners
for sx in (-1,1):
    for sz in (-1,1):
        g=G(sx*7,sz*15); g.bx('concrete',*sorted((sx*5,sx*9.5)),0,.35,*sorted((sz*14,sz*17)),col=True)
        g.bx('dirt',*sorted((sx*5.2,sx*9.3)),.35,.37,*sorted((sz*14.2,sz*16.8)))
        for i in range(16): SC['flowers' if i%2 else 'grass_tuft'].append([sx*rnd.uniform(5.5,9),.37,sz*rnd.uniform(14.4,16.6),rnd.random()*6,1.0])
json.dump(SC,open(f'{ROOT}/data/scatter.json','w'),separators=(',',':'))

# ================= horizon & boundary =================
hz=Model('horizon')
def ring(rad,h,seed,mat_,y0):
    r=random.Random(seed); n=72; prev=None; V=[]
    for i in range(n):
        a=2*PI*i/n; V.append(((math.cos(a)*rad,y0,math.sin(a)*rad),(math.cos(a)*(rad+35),r.uniform(h*.5,h)+math.sin(a*5)*h*.2,math.sin(a)*(rad+35)),(math.cos(a)*(rad+75),y0,math.sin(a)*(rad+75))))
    for i in range(n):
        p,q=V[i],V[(i+1)%n]
        for k in (0,1): 
            for t in ([p[k],q[k],q[k+1]],[p[k],q[k+1],p[k+1]]): hz.tri(mat_,t,(0,1,0))
ring(128,17,3,'grass',-.5); ring(190,36,4,'rock',-1)
hz.quad('dirt',(-260,-.08,-260),(260,-.08,-260),(260,-.08,260),(-260,-.08,260),UP)
for s in (-1,1):
    for a in np.arange(-90,90,5.0):
        if abs(a+2.5)<9: continue
        for axis in (0,1):
            h=rnd.choice([3.2,3.4,3.0,3.3,1.8])
            if axis: hz.bx('brick_grey',a,a+5,0,h,s*91-.4,s*91+.4)
            else: hz.bx('brick_grey',s*91-.4,s*91+.4,0,h,a,a+5)
    hz.solid((s*91.3,6,0),(.6,12,184)); hz.solid((0,6,s*91.3),(184,12,.6))
for i in range(260):
    a=rnd.uniform(0,6.3); d=rnd.uniform(98,135); x,z=math.cos(a)*d,math.sin(a)*d
    h=rnd.uniform(5,9); y=max(0,(d-128)*.3)
    hz.cyl('leaves_dark',(x,y,z),h*.28,h,6,0,caps=False)
prefab(hz,'environment' if False else 'ground')
for g in chunks.values(): prefab(g,'ground')

import extras
extras.emit(INST,FIRES)
total=0
