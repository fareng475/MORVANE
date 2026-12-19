from core import *

TH=0.25; FH=3.2
def wall(m,mat_,axis,fixed,a0,a1,y0,y1,openings,col=True,inner=None):
    """wall along x (axis='x', at z=fixed) or along z; openings=[(u0,u1,v0,v1)] real holes"""
    def put(u0,u1,v0,v1):
        if axis=='x': m.bx(mat_,u0,u1,v0,v1,fixed-TH/2,fixed+TH/2,col=col)
        else: m.bx(mat_,fixed-TH/2,fixed+TH/2,v0,v1,u0,u1,col=col)
    us=sorted({a0,a1,*[o[0] for o in openings],*[o[1] for o in openings]})
    for u0,u1 in zip(us,us[1:]):
        mid=(u0+u1)/2
        holes=sorted((o[2],o[3]) for o in openings if o[0]<mid<o[1])
        y=y0
        for v0,v1 in holes:
            if v0>y: put(u0,u1,y,v0)
            y=max(y,v1)
        if y<y1: put(u0,u1,y,y1)

def stair(m,x,z_from,z_to,y0,y1,w=1.2,mat_='wood_dark'):
    n=16; d=(z_to-z_from)/n
    for i in range(n):
        za,zb=z_from+i*d,z_from+(i+1)*d
        top=y0+(y1-y0)*(i+1)/n
        m.bx(mat_,x-w/2,x+w/2,top-.22,top,min(za,zb),max(za,zb))
    run=z_to-z_from; rise=y1-y0; L=math.hypot(run,rise)
    ang=math.atan2(rise,abs(run))
    R=rot_x(ang if run<0 else -ang)
    c=np.array([x,(y0+y1)/2,(z_from+z_to)/2])-R@np.array([0,.1,0])
    m.solid(c,(w,.2,L),R)

def frame(m,P,u0,u1,v0,v1,fr='paint_white',glass=True,boarded=False,rnd=None):
    """decorative window/door on a facade; P(u,v,depth)->point"""
    def b(mat_,a,bb,c,d,d0,d1):
        p=P(a,c,d0); q=P(bb,d,d1); lo=np.minimum(p,q); hi=np.maximum(p,q)
        m.bx(mat_,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
    if glass: b('glass',u0,u1,v0,v1,0,.03)
    t=.08
    for r in [(u0-t,u1+t,v1,v1+t),(u0-t,u1+t,v0-t,v0),(u0-t,u0,v0,v1),(u1,u1+t,v0,v1)]: b(fr,*r,0,.09)
    b(fr,(u0+u1)/2-.025,(u0+u1)/2+.025,v0,v1,.02,.06)
    b('concrete',u0-.15,u1+.15,v0-.16,v0-.08,0,.18)
    if boarded:
        for k in range(3):
            y=v0+(k+.5)*(v1-v0)/3+(rnd.uniform(-.1,.1))
            b('wood',u0-.15,u1+.15,y-.11,y+.11,.09,.13)

def balcony(m,P,u,v,walk=False):
    p=P(u-1.1,v-.15,0); q=P(u+1.1,v,1.0); lo=np.minimum(p,q); hi=np.maximum(p,q)
    m.bx('concrete',lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],col=True)
    for du in np.linspace(-1.05,1.05,8):
        a=P(u+du,v+.5,.95); m.box('steel_dark',a,(.05,1.0,.05))
    for (ua,ub,da,db) in [(u-1.1,u+1.1,.92,1.0),(u-1.1,u-1.04,0,1),(u+1.04,u+1.1,0,1)]:
        p=P(ua,v+.98,da); q=P(ub,v+1.06,db); lo=np.minimum(p,q); hi=np.maximum(p,q)
        m.bx('steel_dark',lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])

def rubble(m,cx,cz,r,y,rnd,mats,n=30,collide=True):
    for i in range(n):
        a=rnd.uniform(0,6.28); d=r*math.sqrt(rnd.random()); h=(1-d/r)*.8
        sz=(rnd.uniform(.2,.9),rnd.uniform(.1,.4),rnd.uniform(.2,.7))
        R=rot_y(rnd.uniform(0,3))@rot_x(rnd.uniform(-.6,.6))@rot_z(rnd.uniform(-.6,.6))
        m.box(rnd.choice(mats),(cx+math.cos(a)*d,y+rnd.uniform(0,h)+.08,cz+math.sin(a)*d),sz,R)
    if collide: m.solid((cx,y+.2,cz),(r*1.1,.4,r*1.1))

def gable_roof(m,w,d,y,roof,wallm):
    o=.4; rise=min(w,d)*.28
    x0,x1,z0,z1=-w/2-o,w/2+o,-d/2-o,d/2+o
    for sg,ze in ((1,z1),(-1,z0)):
        m.quad(roof,(x0,y,ze),(x1,y,ze),(x1,y+rise,0),(x0,y+rise,0),(0,1,sg))
        m.quad('wood_dark',(x0,y-.02,ze),(x1,y-.02,ze),(x1,y+rise-.02,0),(x0,y+rise-.02,0),(0,-1,-sg))
    for x in (-w/2,w/2):
        m.tri(wallm,[(x,y,-d/2),(x,y,d/2),(x,y+rise*.9,0)],(math.copysign(1,x),0,0))
    m.bx('brick_red',w*.22,w*.22+.6,y+.2,y+rise+.7,-d*.2,-d*.2+.6)
    m.solid((0,y+.1,0),(w,.2,d))

def parapet(m,w,d,y,mat_,gap=None):
    for axis,f,a0,a1,side in [('x',d/2-TH/2,-w/2,w/2,'f'),('x',-d/2+TH/2,-w/2,w/2,'b'),('z',w/2-TH/2,-d/2+TH,d/2-TH,'r'),('z',-w/2+TH/2,-d/2+TH,d/2-TH,'l')]:
        ops=[(gap[1]-.8,gap[1]+.8,y,y+1.2)] if gap and gap[0]==side else []
        wall(m,mat_,axis,f,a0,a1,y,y+.95,ops)

def building(name,w,d,floors,wm,seed,roof='flat',enter=False,shop=False,balc=False,trim='concrete',ruin=0.0,
             roof_access=False,awning='cloth_red',breach=False,side_door=None,roof_gap=None):
    rnd=random.Random(seed); m=Model(name); H=floors*FH
    faces={ # P(u,v,depth)
      'f':(lambda u,v,k: np.array([u,v,d/2+k]),w,'x',d/2-TH/2),
      'b':(lambda u,v,k: np.array([u,v,-d/2-k]),w,'x',-d/2+TH/2),
      'r':(lambda u,v,k: np.array([w/2+k,v,u]),d,'z',w/2-TH/2),
      'l':(lambda u,v,k: np.array([-w/2-k,v,u]),d,'z',-w/2+TH/2)}
    openings={k:[] for k in faces}; decos=[]
    for fl in range(floors):
        y=fl*FH
        for key,(P,L,axis,fix) in faces.items():
            n=max(1,int((L-1.2)/(2.4 if key in 'fb' else 3.2)))
            step=(L-1.0)/n
            for i in range(n):
                u=-L/2+.5+step*(i+.5)
                isdoor=fl==0 and ((key=='f' and i==n//2) or (key=='b' and enter and i==n-1) or (key==side_door and i==n//2))
                if isdoor:
                    o=(u-.7,u+.7,0,2.4)
                elif fl==0 and shop and key=='f':
                    o=(u-step/2+.25,u+step/2-.25,.5,2.6)
                else:
                    if key in 'lr' and (i+fl+seed)%3==0: continue
                    o=(u-.55,u+.55,y+1.0,y+2.35)
                openings[key].append(o); decos.append((key,o,isdoor,fl,i))
    if breach:
        openings['b']=[o for o in openings['b'] if not (o[2]<FH and -1.9<(o[0]+o[1])/2<1.9)]
        openings['b'].append((-1.2,1.2,0,2.6))
        decos=[x for x in decos if not (x[0]=='b' and x[3]==0 and -1.9<(x[1][0]+x[1][1])/2<1.9)]
    if roof_gap: pass
    # walls
    for key,(P,L,axis,fix) in faces.items():
        a0,a1=(-L/2,L/2) if axis=='x' else (-L/2+TH,L/2-TH)
        ops=openings[key] if enter else []
        if ruin>0 and key in 'fbrl':
            seg=max(3,int(L/1.6)); sw=(a1-a0)/seg
            for i in range(seg):
                u0=a0+i*sw; u1=u0+sw; mid=(u0+u1)/2
                k=1-ruin*(rnd.random()*.9+(.35 if (mid>0)==(seed%2==0) else 0))
                if key=='f' and abs(mid)<1.2: k=max(k,.55)
                top=max(1.0,H*min(1,k))
                sub=[(max(o[0],u0),min(o[1],u1),o[2],o[3]) for o in ops if o[0]<u1 and o[1]>u0]
                wall(m,wm,axis,fix,u0,u1,0,top,sub)
        else:
            wall(m,wm,axis,fix,a0,a1,0,H,ops)
    # facade details
    for key,o,isdoor,fl,i in decos:
        P=faces[key][0]; u0,u1,v0,v1=o
        if ruin>0 and v1>H*(1-ruin): continue
        if isdoor:
            if not enter: frame(m,P,u0,u1,.02,v1,'wood_dark',glass=False); p=P(u0,0,0);q=P(u1,v1,.04); lo=np.minimum(p,q);hi=np.maximum(p,q); m.bx('wood',lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
            else: frame(m,P,u0,u1,.02,v1,'wood_dark',glass=False) if False else None
            if enter:
                for ua,ub in ((u0-.1,u0),(u1,u1+.1)):
                    p=P(ua,0,0);q=P(ub,v1+.1,.08); lo=np.minimum(p,q);hi=np.maximum(p,q); m.bx('wood_dark',lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
        elif enter:
            broken=rnd.random()<.55
            t=.07
            for ua,ub,va,vb in [(u0,u1,v0,v0+t),(u0,u1,v1-t,v1),(u0,u0+t,v0,v1),(u1-t,u1,v0,v1),((u0+u1)/2-.03,(u0+u1)/2+.03,v0,v1)]:
                p=P(ua,va,-.1);q=P(ub,vb,.04); lo=np.minimum(p,q);hi=np.maximum(p,q); m.bx('paint_white' if not broken else 'wood_dark',lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
            if broken:
                for k in range(3):
                    a=u0+rnd.random()*(u1-u0-.3)
                    m.tri('glass',[P(a,v0+t,-.05),P(a+.3,v0+t,-.05),P(a+rnd.random()*.3,v0+rnd.uniform(.2,.6),-.05)],P(0,0,1)-P(0,0,0))
            if v0<1.5: # glass sill blocker: walls below already collide
                pass
        else:
            frame(m,P,u0,u1,v0,v1,rnd.choice(['paint_white','wood_dark']) if key=='f' else 'paint_white',boarded=rnd.random()<.14,rnd=rnd)
            if rnd.random()<.07:
                p=P(u0-.1,v1,0);q=P(u1+.1,v1+1.0,.02); lo=np.minimum(p,q);hi=np.maximum(p,q); m.bx('soot',lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
        if balc and key=='f' and fl>0 and i%2==0 and ruin==0: balcony(m,P,(u0+u1)/2,fl*FH+.02)
    # plinth and floor bands
    for key,(P,L,axis,fix) in faces.items():
        bands=[] if ruin>0 else [(fl*FH-.12,fl*FH+.08) for fl in range(1,floors)]
        for v0,v1 in bands:
            p=P(-L/2,v0,0);q=P(L/2,v1,.07); lo=np.minimum(p,q);hi=np.maximum(p,q); m.bx(trim,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
    if shop:
        m.quad(awning,(-w/2+.3,3.0,d/2),(w/2-.3,3.0,d/2),(w/2-.3,2.65,d/2+1.3),(-w/2+.3,2.65,d/2+1.3),(0,1,.2))
        m.quad(awning,(-w/2+.3,2.98,d/2),(w/2-.3,2.98,d/2),(w/2-.3,2.63,d/2+1.3),(-w/2+.3,2.63,d/2+1.3),(0,-1,-.2))
        sk=rnd.uniform(-.09,.09) if rnd.random()<.5 else 0
        m.box(rnd.choice(['paint_blue','paint_green','paint_red','wood']),(0,3.35,d/2+.1),(w*.7,.55,.12),rot_z(sk))
        for i in range(7): m.box('paint_white',(-w*.28+i*w*.09,3.35+math.tan(sk)*(-w*.28+i*w*.09),d/2+.17),(w*.05,.28,.03),rot_z(sk))
    # interior
    y_top=H
    if enter:
        ix0,ix1,iz0,iz1=-w/2+TH,w/2-TH,-d/2+TH,d/2-TH
        lanes=[ix0+.65,ix0+1.95]; z0=iz1-1.5; z1=max(iz0+1.3,z0-4.6)
        m.bx('wood' if not shop else 'sidewalk',ix0,ix1,-.05,.02,iz0,iz1)
        levels=floors if roof_access else floors-1
        for fl in range(1,floors+1):
            y=fl*FH
            is_roof=fl==floors
            if is_roof and roof!='flat': continue
            if ruin>0 and y>H*(1-ruin*.5): continue
            mm='concrete'
            if fl<=levels:
                lx=lanes[(fl-1)%2]; hx0,hx1=lx-.65,lx+.65
                for a,b,c,e in [(ix0,hx0,iz0,iz1),(hx1,ix1,iz0,iz1),(hx0,hx1,iz0,z1),(hx0,hx1,z0,iz1)]:
                    m.bx(mm,a,b,y-.18,y,c,e,col=True)
                if (fl-1)%2==0: stair(m,lx,z0,z1,y-FH,y)
                else: stair(m,lx,z1,z0,y-FH,y)
            else:
                m.bx(mm,ix0,ix1,y-.18,y,iz0,iz1,col=True)
        # furniture
        for fl in range(max(1,floors if ruin==0 else 1)):
            for k in range(3):
                x=rnd.uniform(.3,ix1-.8); z=rnd.uniform(iz0+.8,iz1-2.2); y=fl*FH
                kind=rnd.choice(['table','crate','shelf'])
                if kind=='table':
                    m.bx('wood',x-.6,x+.6,y+.72,y+.8,z-.4,z+.4)
                    for dx in (-.52,.52):
                        for dz in (-.32,.32): m.bx('wood_dark',x+dx-.04,x+dx+.04,y,y+.72,z+dz-.04,z+dz+.04)
                    m.solid((x,y+.4,z),(1.2,.8,.8))
                elif kind=='crate': m.box('wood',(x,y+.4,z),(.8,.8,.8),rot_y(rnd.uniform(0,1.5)),col=True)
                else:
                    zz=iz0+.25
                    for h in (.1,.7,1.3,1.9): m.bx('wood',x-.7,x+.7,y+h,y+h+.06,zz-.2,zz+.2)
                    m.bx('wood_dark',x-.75,x-.7,y,y+2,zz-.2,zz+.2); m.bx('wood_dark',x+.7,x+.75,y,y+2,zz-.2,zz+.2)
                    m.solid((x,y+1,zz),(1.5,2,.4))
    else:
        m.occ.append(((0,H*(1-ruin)/2,0),(w-.6,H*(1-ruin)-.3,d-.6)))
        if ruin>0: m.bx('soot',-w/2+TH,w/2-TH,0,.1,-d/2+TH,d/2-TH)
        else: m.bx('concrete',-w/2+TH,w/2-TH,H-.2,H,-d/2+TH,d/2-TH)
    # roof
    if ruin>0:
        rubble(m,w*.2,d/2+1.0,1.8,0,rnd,[wm,'concrete','wood_dark'],35)
        rubble(m,w*.15,-d*.15,2.2,0,rnd,[wm,'concrete','soot'],30,collide=False)
        for i in range(5): m.box('wood_dark',(rnd.uniform(-w/3,w/3),H*(1-ruin)*.9,rnd.uniform(-d/3,d/3)),(w*.55,.16,.16),rot_y(rnd.uniform(0,3))@rot_z(rnd.uniform(-.35,.35)))
    elif roof=='gable': gable_roof(m,w,d,H,'roof_tile' if seed%3 else 'roof_slate',wm)
    else:
        parapet(m,w,d,H,wm,roof_gap)
        for k in range(rnd.randint(1,3)):
            x=rnd.uniform(.3,w/2-1.2); z=rnd.uniform(-d/2+1.2,0)
            m.bx('metal',x-.5,x+.5,H,H+.6,z-.4,z+.4,col=True)
        if rnd.random()<.6:
            x,z=w/2-1.4,-d/2+1.5
            for dx in (-.5,.5):
                for dz in (-.5,.5): m.bx('steel_dark',x+dx-.05,x+dx+.05,H,H+1.1,z+dz-.05,z+dz+.05)
            m.cyl('metal_rust',(x,H+1.1,z),.75,1.3,10); m.cyl('metal_rust',(x,H+2.4,z),.8,.4,10,r2=0)
    # drain pipe
    if ruin==0: m.bx('metal',-w/2+.15,-w/2+.27,0,H,d/2,d/2+.1)
    prefab(m,'buildings'); return m

def warehouse(name,w,d,seed,wm='brick_grey'):
    rnd=random.Random(seed); m=Model(name); h=5.6
    wall(m,wm,'x',d/2-TH/2,-w/2,w/2,0,h,[(-2,2,0,4),(w/2-2.2,w/2-.9,0,2.4)])
    wall(m,wm,'x',-d/2+TH/2,-w/2,w/2,0,h,[(-w/2+1,-w/2+2.3,0,2.2)])   # hidden rear exit behind crates
    for s in (-1,1):
        wall(m,wm,'z',s*(w/2-TH/2),-d/2+TH,d/2-TH,0,h,[(z-.8,z+.8,3.2,4.4) for z in np.arange(-d/2+2.5,d/2-1.5,3.5)])
    rise=1.8
    for sg in (-1,1):
        m.quad('metal_rust',(sg*(w/2+.3),h,-d/2-.3),(sg*(w/2+.3),h,d/2+.3),(0,h+rise,d/2+.3),(0,h+rise,-d/2-.3),(sg,2,0))
        m.quad('metal',(sg*(w/2+.3),h-.03,-d/2-.3),(sg*(w/2+.3),h-.03,d/2+.3),(0,h+rise-.03,d/2+.3),(0,h+rise-.03,-d/2-.3),(-sg,-2,0))
    for z in (-d/2+TH/2,d/2-TH/2):
        m.tri(wm,[(-w/2,h,z),(w/2,h,z),(0,h+rise,z)],(0,0,z)); m.tri(wm,[(-w/2,h,z),(w/2,h,z),(0,h+rise,z)],(0,0,-z))
    m.box('metal',(-3.3,2,d/2+.12),(2.6,4,.12),col=True); m.bx('steel_dark',-4.8,2.2,4.1,4.25,d/2,d/2+.2)
    m.bx('concrete',-w/2+TH,w/2-TH,-.05,.02,-d/2+TH,d/2-TH)
    for i in range(4):   # crate maze
        x=-w/2+1.0+i*1.05; z=-d/2+2.6
        for k in range(2 if i%3 else 3): m.box('wood',(x,.5+k*1.0,z),(1,1,1),col=True)
    for i in range(10):
        x=rnd.uniform(1.5,w/2-1.2); z=rnd.uniform(-d/2+1.2,d/2-3.5)
        if rnd.random()<.5:
            for k in range(rnd.randint(1,2)): m.box('wood',(x,.55+k*1.1,z),(1.1,1.1,1.1),rot_y(rnd.uniform(-.2,.2)),col=True)
        else: m.cyl(rnd.choice(['metal_rust','paint_blue']),(x,0,z),.4,1.1,10); m.solid((x,.55,z),(.7,1.1,.7))
    for z in np.arange(-d/2+3,d/2-2,4): m.bx('steel_dark',-w/2+.25,w/2-.25,h-.25,h,z-.08,z+.08)
    prefab(m,'buildings'); return m

def townhall():
    m=Model('town_hall'); w,d=22,13; H=2*FH+.6; rnd=random.Random(5)
    front=[(-1.6,1.6,0,3.2)]+[(x-.6,x+.6,1.0,2.7) for x in (-8.5,-5.8,-3.5,3.5,5.8,8.5)]+[(x-.6,x+.6,4.2,5.9) for x in (-8.5,-5.8,-3.2,0,3.2,5.8,8.5)]
    wall(m,'plaster_cream','x',d/2-TH/2,-w/2,w/2,0,H,front)
    wall(m,'plaster_cream','x',-d/2+TH/2,-w/2,w/2,0,H,[(-9,-7.6,0,2.4)]+[(x-.6,x+.6,4.2,5.9) for x in (-6,-2,2,6)])
    for s in (-1,1): wall(m,'plaster_cream','z',s*(w/2-TH/2),-d/2+TH,d/2-TH,0,H,[(z-.6,z+.6,v,v+1.6) for z in (-3,2) for v in (1.0,4.2)])
    for u0,u1,v0,v1 in front[1:]:
        for a,b,c,e in [(u0-.1,u1+.1,v1,v1+.18),(u0-.1,u1+.1,v0-.14,v0),(u0-.08,u0,v0,v1),(u1,u1+.08,v0,v1),((u0+u1)/2-.03,(u0+u1)/2+.03,v0,v1)]:
            m.bx('paint_white',a,b,c,e,d/2-.08,d/2+.14)
    for y in (0,FH+.1,H-.3): 
        if y:
            for s in (-1,1): m.bx('concrete',-w/2-.12,w/2+.12,y,y+.25,s*d/2-.12,s*d/2+.12)
    ix0,ix1,iz0,iz1=-w/2+TH,w/2-TH,-d/2+TH,d/2-TH
    m.bx('cobble',ix0,ix1,-.05,.02,iz0,iz1)
    z0,z1=iz1-1.6,iz1-6.6
    lx=ix0+.8; hx0,hx1=lx-.8,lx+.8
    for a,b,c,e in [(hx1,ix1,iz0,iz1),(hx0,hx1,iz0,z1),(hx0,hx1,z0,iz1)]: m.bx('wood',a,b,FH-.18,FH,c,e,col=True)
    stair(m,lx,z0,z1,0,FH,1.5)
    lx2=ix1-.8
    for a,b,c,e in [(ix0,lx2-.8,iz0,iz1),(lx2-.8,ix1,iz0,z1),(lx2-.8,ix1,z0,iz1)]: m.bx('concrete',a,b,H-.18,H,c,e,col=True)
    stair(m,lx2,z0,z1,FH,H,1.5)
    parapet(m,w,d,H,'plaster_cream')
    for x in (-6.6,-4.4,-2.2,2.2,4.4,6.6):
        m.cyl('paint_white',(x,.3,d/2+2),.3,5.6,12); m.bx('concrete',x-.4,x+.4,0,.3,d/2+1.6,d/2+2.4); m.solid((x,3,d/2+2),(.55,6,.55))
    m.bx('concrete',-7.4,7.4,5.9,6.4,d/2,d/2+2.6,col=True)
    m.tri('plaster_white',[(-7.4,6.4,d/2+2.5),(7.4,6.4,d/2+2.5),(0,8.4,d/2+2.5)],(0,0,1))
    for s in (-1,1): m.quad('roof_slate',(s*7.6,6.4,d/2),(s*7.6,6.4,d/2+2.8),(0,8.55,d/2+2.8),(0,8.55,d/2),(s,3,0))
    m.bx('concrete',-7.4,7.4,0,.12,d/2,d/2+3.2)
    for x0,x1,y0,y1 in [(-2.6,2.6,H,H+4.6)]:
        m.bx('brick_brown',x0,x1,y0,y1,-2.6,2.6,col=True)
    m.cyl('roof_slate',(0,H+4.6,0),3.9,2.8,4,r2=0,R=rot_y(math.pi/4))
    m.cyl('paint_white',(0,H+2.9,2.6),1.1,.1,20,R=rot_x(math.pi/2))
    m.box('black',(0,H+3.3,2.73),(.1,.8,.02)); m.box('black',(.28,H+2.9,2.73),(.6,.1,.02))
    for x in (-4.6,4.6): m.box('cloth_red',(x,4.6,d/2+.16),(1.0,2.6,.05))
    for x in (-5,0,5):
        m.bx('wood',x-1.4,x+1.4,.75,.85,-3,-2); m.bx('wood_dark',x-1.3,x+1.3,0,.75,-2.9,-2.8); m.solid((x,.45,-2.5),(2.8,.9,1))
    rubble(m,9,d/2+1.5,1.6,0,rnd,['plaster_cream','concrete'],25)
    prefab(m,'buildings'); return m
