import json, struct, math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT='/home/claude/OrcSiegeCity'
for d in ['textures','materials','models/buildings','models/props','models/nature','models/ground','scenes/buildings','scenes/props','scenes/nature','scenes/environment','scenes/ground','scripts','data']:
    os.makedirs(f'{ROOT}/{d}',exist_ok=True)

# ---------- textures (tileable) ----------
rng=np.random.default_rng(7)
def noise(n,scale):
    g=rng.random((scale,scale)).astype(np.float32)
    g=np.tile(g,(3,3))
    im=Image.fromarray((g*255).astype(np.uint8)).resize((n*3,n*3),Image.BICUBIC)
    return np.asarray(im,np.float32)[n:2*n,n:2*n]/255-0.5
def base(n,col,amp):
    v=noise(n,6)*.5+noise(n,24)*.35+noise(n,128)*.45
    return np.clip(np.array(col,np.float32)[None,None,:]+v[:,:,None]*amp,0,255)
def img(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGB')
N=256
def tex_asphalt(): 
    a=base(N,(62,63,66),34); a+=((rng.random((N,N))>.96)*30)[:,:,None]; return img(a)
def tex_concrete(c=(150,147,140)): return img(base(N,c,36))
def tex_paving(c,cell,mortar):
    a=base(N,c,30); k=N//cell
    for i in range(cell):
        for j in range(cell):
            off=(j%2)*k//2
            x=(i*k+off)%N; a[j*k:(j+1)*k, np.arange(x,x+k)%N]+=rng.uniform(-14,14)
            a[j*k:(j+1)*k, x:x+2]=mortar
        a[i*k:i*k+2,:]=mortar
    return img(a)
def tex_brick(c,m=(148,138,124)):
    a=base(N,m,24); rows=16; bh=N//rows; bw=N//6
    for r in range(rows):
        for i in range(6):
            x=i*(N/6)+(r%2)*bw/2
            xs=np.arange(int(x)+2,int(x+N/6)-1)%N
            col=np.array(c)+rng.uniform(-24,20)
            a[r*bh+2:(r+1)*bh-1, xs]=col+noise(N,96)[r*bh+2:(r+1)*bh-1][:,xs][:,:,None]*40
    return img(a)
def tex_plaster():
    a=base(N,(214,208,196),26)+noise(N,3)[:,:,None]*30; return img(a)
def tex_wood():
    a=base(N,(112,82,54),22)
    for i in range(8):
        a[:,i*32:i*32+2]=(45,32,22); a[:,i*32+2:(i+1)*32]+=rng.uniform(-16,16)
    return img(a+np.sin(np.arange(N)*.7)[None,:,None]*5+noise(N,48)[:,:,None]*24)
def tex_roof():
    a=base(N,(128,66,48),30)
    for r in range(8):
        a[r*32:r*32+4]*=.6
        for i in range(10): 
            x=int(i*25.6+(r%2)*12)%N; a[r*32:(r+1)*32,x:x+2]*=.65
    return img(a)
def tex_metal():
    a=base(N,(128,132,134),22)+np.sin(np.arange(N)/N*2*np.pi*16)[None,:,None]*24
    rust=np.clip(noise(N,8)*3,0,1)[:,:,None]; return img(a*(1-rust*.6)+np.array((112,62,34))*rust*.6)
for name,im in {'asphalt':tex_asphalt(),'concrete':tex_concrete(),'sidewalk':tex_paving((146,142,134),4,(92,90,86)),
 'cobble':tex_paving((132,122,108),8,(78,72,66)),'brick_red':tex_brick((140,66,48)),'brick_brown':tex_brick((116,86,62)),
 'brick_grey':tex_brick((122,118,112),(96,92,88)),'plaster':tex_plaster(),'wood':tex_wood(),'roof':tex_roof(),'metal':tex_metal(),
 'grass':img(base(N,(76,96,48),50)),'dirt':img(base(N,(104,82,58),48)),'bark':img(base(N,(78,62,48),50)),
 'leaves':img(base(N,(62,88,44),90)),'rock':img(base(N,(112,110,104),60))}.items():
    im.save(f'{ROOT}/textures/{name}.png')
a=np.zeros((128,128,4),np.uint8); yy,xx=np.mgrid[0:128,0:128]
r=np.hypot(xx-64,yy-64)/64
a[...,:3]=255; a[...,3]=(np.clip(1-r,0,1)**1.4*np.clip(1+noise(128,10),0,1)*255).clip(0,255)
Image.fromarray(a,'RGBA').save(f'{ROOT}/textures/smoke.png')

# ---------- materials ----------
MATS={}
def mat(name,tex=None,tint=(255,255,255),rough=.92,metal=0.0,uv=2.0,emit=None,double=False):
    MATS[name]=dict(tex=tex,tint=tint,rough=rough,metal=metal,uv=uv,emit=emit,double=double)
mat('asphalt','asphalt',uv=4); mat('concrete','concrete',uv=3); mat('sidewalk','sidewalk',uv=2); mat('cobble','cobble',uv=2.5)
mat('brick_red','brick_red'); mat('brick_brown','brick_brown'); mat('brick_grey','brick_grey')
for n,t in [('white',(245,240,230)),('cream',(232,210,166)),('blue',(150,174,190)),('green',(160,178,146)),('terra',(206,142,112)),('yellow',(220,186,108)),('grey',(168,168,166))]:
    mat('plaster_'+n,'plaster',t,uv=3)
mat('wood','wood',uv=1.6); mat('wood_dark','wood',(150,130,120),uv=1.6); mat('roof_tile','roof'); mat('roof_slate','roof',(130,150,175))
mat('metal','metal',rough=.6,metal=.35); mat('metal_rust','metal',(196,140,110),rough=.8,metal=.2); mat('grass','grass',uv=4,double=True)
mat('dirt','dirt',uv=4); mat('bark','bark',uv=1); mat('leaves','leaves',uv=1.5); mat('leaves_dark','leaves',(160,186,170),uv=1.5)
mat('leaves_autumn','leaves',(255,196,120),uv=1.5); mat('rock','rock',uv=2)
def flat(n,c,rough=.7,metal=0.0,emit=None): mat(n,None,c,rough,metal,1,emit)
flat('glass',(44,62,74),.12,.4); flat('black',(24,24,26),.9); flat('soot',(34,30,28),1); flat('paint_white',(212,212,204))
flat('paint_yellow',(206,166,52)); flat('paint_red',(150,42,34),.45,.2); flat('paint_blue',(46,78,120),.45,.2); flat('paint_green',(62,96,66),.5,.2)
flat('steel_dark',(52,56,60),.5,.5); flat('sand',(150,128,92),1); flat('cloth_red',(140,48,40),.95); flat('cloth_blue',(54,84,112),.95)
flat('lamp',(255,226,170),.4,0,(255,190,110)); flat('flower_red',(186,52,46)); flat('flower_yellow',(226,190,52)); flat('water',(46,70,72),.05,.3)
flat('ember',(255,120,30),1,0,(255,90,10))

def lin(c): return [((v/255)/12.92 if v/255<=.04045 else (((v/255)+.055)/1.055)**2.4) for v in c]

def write_tres():
    for n,m in MATS.items():
        ext=f'[ext_resource type="Texture2D" path="res://textures/{m["tex"]}.png" id="1"]\n\n' if m['tex'] else ''
        c=[v/255 for v in m['tint']]
        s=f'[gd_resource type="StandardMaterial3D" format=3]\n\n{ext}[resource]\nresource_name = "{n}"\nalbedo_color = Color({c[0]:.3f}, {c[1]:.3f}, {c[2]:.3f}, 1)\n'
        if m['tex']: s+='albedo_texture = ExtResource("1")\ntexture_filter = 5\n'
        s+=f'roughness = {m["rough"]}\nmetallic = {m["metal"]}\n'
        if m['double']: s+='cull_mode = 2\n'
        if m['emit']:
            e=[v/255 for v in m['emit']]; s+=f'emission_enabled = true\nemission = Color({e[0]:.3f}, {e[1]:.3f}, {e[2]:.3f}, 1)\nemission_energy_multiplier = 1.6\n'
        open(f'{ROOT}/materials/{n}.tres','w').write(s)

# ---------- geometry ----------
def rot_y(a):
    c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rot_x(a):
    c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rot_z(a):
    c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])

class Model:
    def __init__(s,name):
        s.name=name; s.g={}; s.col=[]; s.occ=[]
    def tri(s,m,pts,normal=None,uvs=None):
        p=[np.array(q,float) for q in pts]
        n=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(n)
        if l<1e-9: return
        n/=l
        if normal is not None and np.dot(n,normal)<0:
            p=[p[0],p[2],p[1]]; n=-n
            if uvs: uvs=[uvs[0],uvs[2],uvs[1]]
        g=s.g.setdefault(m,([],[],[]))
        sc=MATS[m]['uv']
        if uvs is None:
            ax=int(np.argmax(abs(n)))
            uvs=[((q[2],q[1]*-1) if ax==0 else (q[0],q[2]) if ax==1 else (q[0],-q[1])) for q in p]
            uvs=[(u/sc,v/sc) for u,v in uvs]
        for q,uv in zip(p,uvs): g[0].append(q); g[1].append(n); g[2].append(uv)
    def quad(s,m,a,b,c,d,normal=None):
        s.tri(m,[a,b,c],normal); s.tri(m,[a,c,d],normal)
    def box(s,m,center,size,R=None,col=False,skip_bottom=False):
        c=np.array(center,float); h=np.array(size,float)/2
        R=np.eye(3) if R is None else R
        for ax in range(3):
            for sg in (-1,1):
                if skip_bottom and ax==1 and sg<0: continue
                u,v=[i for i in range(3) if i!=ax]
                pts=[]
                for du,dv in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    p=np.zeros(3); p[ax]=sg*h[ax]; p[u]=du*h[u]; p[v]=dv*h[v]; pts.append(c+R@p)
                n=np.zeros(3); n[ax]=sg
                s.quad(m,*pts,normal=R@n)
        if col: s.col.append((c,np.array(size,float),R))
    def bx(s,m,x0,x1,y0,y1,z0,z1,col=False,**k):
        if x1-x0<.005 or y1-y0<.005 or z1-z0<.005: return
        s.box(m,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),col=col,**k)
    def solid(s,center,size,R=None): s.col.append((np.array(center,float),np.array(size,float),np.eye(3) if R is None else R))
    def cyl(s,m,base,r,h,seg=8,r2=None,R=None,caps=True):
        r2=r if r2 is None else r2; R=np.eye(3) if R is None else R; b=np.array(base,float)
        P=lambda a,y,rr: b+R@np.array([math.cos(a)*rr,y,math.sin(a)*rr])
        for i in range(seg):
            a0,a1=i*2*math.pi/seg,(i+1)*2*math.pi/seg; am=(a0+a1)/2
            out=R@np.array([math.cos(am),0,math.sin(am)])
            s.tri(m,[P(a0,0,r),P(a1,0,r),P(a1,h,r2)],out); s.tri(m,[P(a0,0,r),P(a1,h,r2),P(a0,h,r2)],out)
            if caps:
                if r2>0: s.tri(m,[P(a0,h,r2),P(a1,h,r2),b+R@np.array([0,h,0])],R@np.array([0,1,0]))
                s.tri(m,[P(a0,0,r),P(a1,0,r),b],R@np.array([0,-1,0]))
    def blob(s,m,c,rad,rnd,jit=.25,seg=7,rings=5):
        c=np.array(c,float); V=[]
        for j in range(rings+1):
            t=math.pi*j/rings; row=[]
            for i in range(seg):
                a=2*math.pi*i/seg+j*.4
                k=1+rnd.uniform(-jit,jit) if 0<j<rings else 1
                row.append(c+np.array([math.sin(t)*math.cos(a)*rad[0]*k,math.cos(t)*rad[1]*k,math.sin(t)*math.sin(a)*rad[2]*k]))
            V.append(row)
        for j in range(rings):
            for i in range(seg):
                q=[V[j][i],V[j][(i+1)%seg],V[j+1][(i+1)%seg],V[j+1][i]]
                for t in ([q[0],q[1],q[2]],[q[0],q[2],q[3]]):
                    s.tri(m,t,np.mean(t,axis=0)-c)
    def tris(s): return sum(len(g[0]) for g in s.g.values())//3

    def save_glb(s,sub):
        bin_=bytearray(); views=[]; accs=[]; prims=[]; mats=[]; images=[]; texs=[]
        def add(arr,typ,minmax=False):
            a=np.asarray(arr,np.float32)
            views.append({'buffer':0,'byteOffset':len(bin_),'byteLength':a.nbytes,'target':34962}); bin_.extend(a.tobytes())
            acc={'bufferView':len(views)-1,'componentType':5126,'count':len(a),'type':typ}
            if minmax: acc['min']=a.min(0).tolist(); acc['max']=a.max(0).tolist()
            accs.append(acc); return len(accs)-1
        for mname,(V,Nn,UV) in s.g.items():
            m=MATS[mname]
            pbr={'baseColorFactor':lin(m['tint'])+[1],'roughnessFactor':m['rough'],'metallicFactor':m['metal']}
            if m['tex']:
                uri=f'../../textures/{m["tex"]}.png'
                if uri not in images: images.append(uri); texs.append({'source':len(images)-1,'sampler':0})
                pbr['baseColorTexture']={'index':images.index(uri)}
            md={'name':mname,'pbrMetallicRoughness':pbr,'doubleSided':m['double']}
            if m['emit']: md['emissiveFactor']=lin(m['emit'])
            mats.append(md)
            prims.append({'attributes':{'POSITION':add(V,'VEC3',True),'NORMAL':add(Nn,'VEC3'),'TEXCOORD_0':add(UV,'VEC2')},'material':len(mats)-1})
        js={'asset':{'version':'2.0','generator':'orcsiege-gen'},'scene':0,'scenes':[{'nodes':[0]}],
            'nodes':[{'name':s.name,'mesh':0}],'meshes':[{'name':s.name,'primitives':prims}],'materials':mats,
            'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(bin_)}]}
        if images: js.update(images=[{'uri':u} for u in images],textures=texs,samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}])
        j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
        b=bytes(bin_)+b'\0'*(-len(bin_)%4)
        with open(f'{ROOT}/models/{sub}/{s.name}.glb','wb') as f:
            f.write(struct.pack('<III',0x46546C67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(b),0x004E4942)+b)

def T(R,p):
    v=[*R[0],*R[1],*R[2],*p]
    return 'Transform3D('+', '.join(f'{round(float(x),5)+0:g}' for x in v)+')'

def prefab(model,sub,extra_nodes=''):
    """GLB + .tscn (visual + collision + occluders)"""
    model.save_glb(sub)
    n=model.name; subs=[]; nodes=[]; shapes={}
    for i,(c,size,R) in enumerate(model.col):
        key=tuple(np.round(size,3))
        if key not in shapes:
            shapes[key]=f'b{len(shapes)}'
            subs.append(f'[sub_resource type="BoxShape3D" id="{shapes[key]}"]\nsize = Vector3({key[0]:g}, {key[1]:g}, {key[2]:g})\n')
        nodes.append(f'[node name="C{i}" type="CollisionShape3D" parent="Body"]\ntransform = {T(R,c)}\nshape = SubResource("{shapes[key]}")\n')
    for i,(c,size) in enumerate(model.occ):
        subs.append(f'[sub_resource type="BoxOccluder3D" id="o{i}"]\nsize = Vector3({size[0]:g}, {size[1]:g}, {size[2]:g})\n')
        nodes.append(f'[node name="Occ{i}" type="OccluderInstance3D" parent="."]\ntransform = {T(np.eye(3),c)}\noccluder = SubResource("o{i}")\n')
    s=f'[gd_scene load_steps={2+len(subs)} format=3]\n\n[ext_resource type="PackedScene" path="res://models/{sub}/{n}.glb" id="m"]\n\n'
    s+='\n'.join(subs)+('\n' if subs else '')
    s+=f'[node name="{n}" type="Node3D"]\n\n[node name="Model" parent="." instance=ExtResource("m")]\n\n'
    if model.col: s+='[node name="Body" type="StaticBody3D" parent="."]\n\n'
    s+='\n'.join(nodes)+extra_nodes
    open(f'{ROOT}/scenes/{sub}/{n}.tscn','w').write(s)
