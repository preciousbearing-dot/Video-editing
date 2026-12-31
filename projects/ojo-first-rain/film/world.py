"""OJO world: cracked laterite, heavy glass bottle with a raindrop-shaped heart, clay cap. 1 unit = 1 cm."""
import bpy, os, math, numpy as np
from mathutils import Vector, Matrix
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__))
# ---------- noise
_R=np.random.RandomState(4); _T=_R.rand(8,256,256)
def vn(x,y,s=0):
    x=np.asarray(x)%256; y=np.asarray(y)%256; xi=x.astype(int); yi=y.astype(int); fx=x-xi; fy=y-yi; fx=fx*fx*fx*(fx*(fx*6-15)+10); fy=fy*fy*fy*(fy*(fy*6-15)+10); T=_T[s%8]; a=xi%256;b=(xi+1)%256;c=yi%256;d=(yi+1)%256
    return (T[a,c]*(1-fx)+T[b,c]*fx)*(1-fy)+(T[a,d]*(1-fx)+T[b,d]*fx)*fy-.5
def fbm(x,y,o=5,s=0,g=.5):
    r=0;a=1
    for k in range(o): r=r+a*vn(x*2**k+17.3*k,y*2**k+9.1*k,s+k); a*=g
    return r
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------- mesh helper
def mesh(name,V,F,mats=(),mi=None,smooth=True,attrs=None):
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); m=bpy.data.meshes.new(name); n=F.shape[1]
    m.vertices.add(len(V)); m.vertices.foreach_set('co',V.ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,n,dtype=np.int32))
    for a in mats: m.materials.append(a)
    if mi is not None: m.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    m.update(calc_edges=True)
    if smooth: m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for k,v in (attrs or {}).items(): m.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,np.float32).ravel())
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
def gridfaces(r,c,wrap=False):
    i=np.arange(r-1)[:,None]*c; j=np.arange(c if wrap else c-1)[None]; k=(j+1)%c; return np.stack([i+j,i+k,i+c+k,i+c+j],-1).reshape(-1,4)
# ---------- materials
class NT:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('OutputMaterial')
    def n(s,ty,**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        for a,b in k.items():
            if hasattr(x,a) and a not in('Scale',): setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,x,**k):
        for a,b in k.items(): x.inputs[a.replace('_',' ')].default_value=b
        return x
def m_earth(wet=0.):
    t=NT('earth'); p=t.n('BsdfPrincipled'); g=t.n('NewGeometry'); n1=t.n('TexNoise'); t.set(n1,Scale=.35,Detail=8.); n2=t.n('TexNoise'); t.set(n2,Scale=9.,Detail=8.); t.l(g.outputs['Position'],n1.inputs['Vector']); t.l(g.outputs['Position'],n2.inputs['Vector'])
    r=t.n('ValToRGB'); e=r.color_ramp.elements; e[0].position=.32; e[0].color=(.20,.050,.018,1); e[1].position=.70; e[1].color=(.50,.20,.085,1); m=e.new(.5); m.color=(.36,.105,.038,1); t.l(n1.outputs[0],r.inputs[0])
    mx=t.n('MixRGB',blend_type='MULTIPLY'); mx.inputs[0].default_value=.75; r2=t.n('ValToRGB'); e=r2.color_ramp.elements; e[0].position=.35; e[0].color=(.45,.42,.40,1); e[1].position=.62; e[1].color=(1.15,1.1,1.05,1); t.l(n2.outputs[0],r2.inputs[0]); t.l(r.outputs[0],mx.inputs[1]); t.l(r2.outputs[0],mx.inputs[2])
    a=t.n('Attribute',attribute_name='deep'); mz=t.n('MixRGB',blend_type='MIX'); mz.inputs[2].default_value=(.035,.009,.004,1); t.l(a.outputs['Fac'],mz.inputs[0]); t.l(mx.outputs[0],mz.inputs[1])
    w=t.n('Attribute',attribute_name='wet'); mw=t.n('MixRGB',blend_type='MULTIPLY'); mw.inputs[2].default_value=(.50,.36,.30,1); t.l(w.outputs['Fac'],mw.inputs[0]); t.l(mz.outputs[0],mw.inputs[1]); t.l(mw.outputs[0],p.inputs['Base Color'])
    rr=t.n('MapRange'); rr.inputs['To Min'].default_value=.93; rr.inputs['To Max'].default_value=.16; t.l(w.outputs['Fac'],rr.inputs['Value']); t.l(rr.outputs[0],p.inputs['Roughness'])
    b=t.n('Bump'); t.set(b,Strength=.55,Distance=.05); n3=t.n('TexNoise'); t.set(n3,Scale=26.,Detail=6.); t.l(g.outputs['Position'],n3.inputs['Vector']); t.l(n3.outputs[0],b.inputs['Height']); t.l(b.outputs[0],p.inputs['Normal']); t.set(p,Specular_IOR_Level=.25); t.l(p.outputs[0],t.out.inputs[0]); return t.m
def m_glass(name,ior,shadow=(.93,.95,.93),dust=False,rough=0.,vol=None,bump=0.):
    t=NT(name); g=t.n('BsdfGlass'); t.set(g,IOR=ior,Roughness=rough); g.inputs['Color'].default_value=(1,1,1,1); lp=t.n('LightPath'); tr=t.n('BsdfTransparent'); tr.inputs[0].default_value=(*shadow,1); mx=t.n('MixShader'); t.l(lp.outputs['Is Shadow Ray'],mx.inputs[0]); t.l(g.outputs[0],mx.inputs[1]); t.l(tr.outputs[0],mx.inputs[2]); last=mx
    tc=t.n('TexCoord')
    if bump:
        n=t.n('TexNoise'); t.set(n,Scale=.55,Detail=1.); t.l(tc.outputs['Object'],n.inputs['Vector']); b=t.n('Bump'); t.set(b,Strength=bump,Distance=.25); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],g.inputs['Normal'])
    if dust:
        ca=t.n('Attribute',attribute_name='cut'); cm=t.n('Math',operation='MULTIPLY'); cm.inputs[1].default_value=float(os.environ.get('FROST','.10')); t.l(ca.outputs['Fac'],cm.inputs[0]); t.l(cm.outputs[0],g.inputs['Roughness'])
        d=t.n('BsdfDiffuse'); d.inputs[0].default_value=(.52,.22,.10,1); tl=t.n('BsdfTranslucent'); tl.inputs[0].default_value=(.55,.24,.10,1); md=t.n('MixShader'); md.inputs[0].default_value=.4; t.l(d.outputs[0],md.inputs[1]); t.l(tl.outputs[0],md.inputs[2])
        a=t.n('Attribute',attribute_name='dust'); n1=t.n('TexNoise'); t.set(n1,Scale=1.1,Detail=9.,Roughness=.68); n2=t.n('TexNoise'); t.set(n2,Scale=30.,Detail=3.); t.l(tc.outputs['Object'],n1.inputs['Vector']); t.l(tc.outputs['Object'],n2.inputs['Vector'])
        r1=t.n('MapRange'); t.set(r1,From_Min=.36,From_Max=.72); t.l(n1.outputs[0],r1.inputs['Value']); r2=t.n('MapRange'); t.set(r2,From_Min=.38,From_Max=.66,To_Min=.35,To_Max=1.3); t.l(n2.outputs[0],r2.inputs['Value'])
        k=t.n('Math',operation='MULTIPLY'); t.l(r1.outputs[0],k.inputs[0]); t.l(r2.outputs[0],k.inputs[1]); k2=t.n('Math',operation='MULTIPLY',use_clamp=True); t.l(k.outputs[0],k2.inputs[0]); t.l(a.outputs['Fac'],k2.inputs[1])
        a2=t.n('Attribute',attribute_name='letter'); k3=t.n('Math',operation='MULTIPLY'); k3.inputs[1].default_value=.86; t.l(a2.outputs['Fac'],k3.inputs[0]); k4=t.n('Math',operation='MAXIMUM'); t.l(k2.outputs[0],k4.inputs[0]); t.l(k3.outputs[0],k4.inputs[1])
        fin=t.n('MixShader'); t.l(k4.outputs[0],fin.inputs[0]); t.l(mx.outputs[0],fin.inputs[1]); t.l(md.outputs[0],fin.inputs[2]); last=fin
        ink=t.n('Attribute',attribute_name='ink'); pi_=t.n('BsdfPrincipled'); kind=os.environ.get('INK','carved')
        if kind=='gold': t.set(pi_,Metallic=1.,Roughness=.30); pi_.inputs['Base Color'].default_value=(1.,.72,.36,1); pi_.inputs['Emission Color'].default_value=(1.,.62,.26,1); pi_.inputs['Emission Strength'].default_value=.18
        elif kind=='dark': t.set(pi_,Roughness=.38); pi_.inputs['Base Color'].default_value=(.045,.012,.004,1)
        else: t.set(pi_,Roughness=.55); pi_.inputs['Base Color'].default_value=(.95,.86,.70,1); pi_.inputs['Emission Color'].default_value=(1.,.86,.62,1); pi_.inputs['Emission Strength'].default_value=.55
        if kind=='carved':   # dark carved letters with a fine polished gold edge
            t.set(pi_,Roughness=.42,Metallic=0.); pi_.inputs['Base Color'].default_value=(.050,.013,.004,1); pi_.inputs['Emission Strength'].default_value=0.; rmA=t.n('Attribute',attribute_name='rim'); gd=t.n('BsdfPrincipled'); t.set(gd,Metallic=1.,Roughness=.20); gd.inputs['Base Color'].default_value=(1.,.76,.40,1); gd.inputs['Emission Color'].default_value=(1.,.70,.32,1); gd.inputs['Emission Strength'].default_value=.20; fr=t.n('MixShader'); t.l(rmA.outputs['Fac'],fr.inputs[0]); t.l(last.outputs[0],fr.inputs[1]); t.l(gd.outputs[0],fr.inputs[2]); last=fr
        fi=t.n('MixShader'); t.l(ink.outputs['Fac'],fi.inputs[0]); t.l(last.outputs[0],fi.inputs[1]); t.l(pi_.outputs[0],fi.inputs[2]); last=fi
    t.l(last.outputs[0],t.out.inputs[0])
    if vol: v=t.n('VolumeAbsorption'); v.inputs[0].default_value=(*vol[0],1); v.inputs[1].default_value=vol[1]; t.l(v.outputs[0],t.out.inputs[1])
    return t.m
def m_clay():
    t=NT('clay'); p=t.n('BsdfPrincipled'); tc=t.n('TexCoord'); n=t.n('TexNoise'); t.set(n,Scale=1.6,Detail=9.,Roughness=.65); t.l(tc.outputs['Object'],n.inputs['Vector']); r=t.n('ValToRGB'); e=r.color_ramp.elements; e[0].position=.33; e[0].color=(.13,.028,.012,1); e[1].position=.68; e[1].color=(.50,.17,.075,1); m=e.new(.5); m.color=(.33,.078,.030,1); t.l(n.outputs[0],r.inputs[0]); t.l(r.outputs[0],p.inputs['Base Color']); t.set(p,Roughness=.9,Specular_IOR_Level=.3)
    n2=t.n('TexNoise'); t.set(n2,Scale=14.,Detail=8.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('Bump'); t.set(b,Strength=.8,Distance=.06); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],p.inputs['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return t.m
def m_simple(name,col,rough,metal=0.):
    t=NT(name); p=t.n('BsdfPrincipled'); t.set(p,Roughness=rough,Metallic=metal); p.inputs['Base Color'].default_value=(*col,1); n=t.n('TexNoise'); t.set(n,Scale=6.,Detail=6.); b=t.n('Bump'); t.set(b,Strength=.25,Distance=.03); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],p.inputs['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return t.m
# ---------- ground
_c=np.random.RandomState(11); _P=np.stack(np.meshgrid(np.arange(-70,70),np.arange(-70,70)),-1).reshape(-1,2)*6.4+_c.uniform(-2.9,2.9,(19600,2)); _K=cKDTree(_P); _H=_c.uniform(-.28,.28,19600)
GLOW=2.3; BOT=(0.,0.); TILT=math.radians(7); YAW=math.radians(-14); SINK=1.45
def height(x,y,extra=None):
    """ground height, crack depth 0..1"""
    s=np.shape(x); wx=x+1.5*fbm(x*.35,y*.35,4,1)+.25*fbm(x*2.5,y*2.5,3,2); wy=y+1.5*fbm(x*.35+40,y*.35,4,3)+.25*fbm(x*2.5,y*2.5+30,3,4); d,i=_K.query(np.stack([wx.ravel(),wy.ravel()],1),k=2); p1=_P[i[:,0]]; p2=_P[i[:,1]]; e=((d[:,1]**2-d[:,0]**2)/(2*np.linalg.norm(p2-p1,axis=1)+1e-6)).reshape(s); hh=_H[i[:,0]].reshape(s)
    r=np.hypot(x-BOT[0],y-BOT[1]); near=1-ss(3.2,5.6,r+1.2*fbm(x*.3,y*.3,3,6)); wd=.17+.11*fbm(x*.2,y*.2,3,5); cr=1-ss(wd,wd+.30,e); cr=cr*(1-near)
    curl=.22*np.exp(-np.maximum(e-wd-.25,0)/.75)*(1-near)
    h=hh*(1-near)+curl+.55*fbm(x*.05,y*.05,3,2)+.10*fbm(x*.8,y*.8,6,3,.55)-1.5*cr
    c,s_=math.cos(-YAW),math.sin(-YAW); lx=c*x-s_*y; ly=s_*x+c*y; q=np.maximum(np.hypot(np.maximum(abs(lx)-2.4,0),np.maximum(abs(ly)-.9,0))-.8,0)
    h+=near*(1.05*np.exp(-q/1.6)*(1+.55*fbm(x*.6,y*.6,4,7))-.05); return h,cr
def ground(mat,extra=None,n=1500,wet=None):
    u=np.linspace(-1,1,n); x=np.sign(u)*(13*abs(u)+22*abs(u)**3+900*abs(u)**9); X,Y=np.meshgrid(x,x,indexing='ij'); H,C=height(X,Y); w=np.zeros_like(H)
    if extra: H,w=extra(X,Y,H,w)
    V=np.stack([X,Y,H],-1).reshape(-1,3); return mesh('ground',V,gridfaces(n,n)[:,::-1],[mat],attrs={'deep':C,'wet':w})
def ico(sub=1):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1); v=np.array([p.co[:] for p in b.verts]); f=np.array([[q.index for q in p.verts] for p in b.faces]); b.free(); return v,f
def grains(pos,size,mat,name='grains',seed=1,sub=2,attrs=None,rough=.3):
    R=np.random.RandomState(seed); v,f=ico(sub); n=len(pos); B=np.stack([v*(1+rough*R.randn(len(v),1)*(.55 if sub>1 else .6)) for _ in range(12)]); k=R.randint(0,12,n); a=R.randn(n,3,3); q=np.linalg.qr(a)[0]; sc=size[:,None]*R.uniform(.6,1.25,(n,3)); V=np.einsum('nij,nvj->nvi',q,B[k]*sc[:,None])+pos[:,None]; F=(f[None]+(np.arange(n)*len(v))[:,None,None]).reshape(-1,3)
    A={'deep':np.zeros(n*len(v)),'wet':np.repeat(attrs,len(v)) if attrs is not None else np.zeros(n*len(v))}; return mesh(name,V.reshape(-1,3),F,[mat],attrs=A,smooth=False)
def scatter(mat,n=26000,extra=None,calm=None,far=None):
    # calm(x,y)->0..1 shrinks stones where something small must stay visible
    R=np.random.RandomState(8); fx_,fy_,fr_=far or (0,-6,34); r=fr_*R.rand(n)**.8; a=R.uniform(0,6.283,n); x=r*np.cos(a)+fx_; y=r*np.sin(a)+fy_; h,c=height(x,y); s=.018+.05*R.pareto(3.2,n); s=np.minimum(s,.34); w=np.zeros(n)
    if calm: s=np.minimum(s,.34*(1-calm(x,y))+.05)
    if extra: h,w=extra(x,y,h,w)
    return grains(np.stack([x,y,h+s*.3],1),s,mat,attrs=w)
# ---------- bottle
HW,HD,HT=3.25,1.75,8.3
def textmask():
    f=ImageFont.truetype(f'{HERE}/Marcellus-Regular.ttf',360); im=Image.new('L',(1400,800)); d=ImageDraw.Draw(im); x=0; b=[]
    word='\u00d2J\u00d2'; tr=38; W=sum(d.textlength(c,font=f) for c in word)+tr*2; x=700-W/2
    for c in word: d.text((x,690),c,font=f,fill=255,anchor='ls',stroke_width=int(os.environ.get('BOLD','12')),stroke_fill=255); x+=d.textlength(c,font=f)+tr
    A=np.asarray(im).copy(); y0=690+d.textbbox((0,0),'O',font=f,anchor='ls')[1]-int(os.environ.get('BOLD','12'))-1; up=11; B=A.copy(); B[:y0]=0; B[:y0-up]=np.maximum(B[:y0-up],A[up:y0])   # lift the accents clear of the O
    return B.astype(np.float32)/255
NS,NX,NZ=1400/6.75*1.0,.20,3.27   # name: pixels per cm, place on the front face
def cut(M):
    """wheel-cut letters: a V groove whose two polished facets meet in a sharp line down the middle of each stroke"""
    from scipy.ndimage import distance_transform_edt as edt
    d=(edt(M>.5)-edt(M<=.5)); return gaussian_filter(d,1.0)/NS
def bottle(mats,letters=True,dustk=1.):
    glass,liq_side,liq_top,air,clay,brass=mats; root=bpy.data.objects.new('bottle',None); bpy.context.scene.collection.objects.link(root); parts=[]
    # outline: rounded rectangle walked by perimeter, dense on the front
    rc=1.08
    def outline(n_front,n_side):
        a=[]; 
        xs=np.linspace(-(HW-rc),HW-rc,n_front); a+=[(x,-HD) for x in xs[:-1]]
        arc=lambda cx,cy,t0,m:[(cx+rc*math.cos(t),cy+rc*math.sin(t)) for t in np.linspace(t0,t0+math.pi/2,m)[:-1]]
        a+=arc(HW-rc,-HD+rc,-math.pi/2,70); a+=[(HW,y) for y in np.linspace(-HD+rc,HD-rc,n_side)[:-1]]; a+=arc(HW-rc,HD-rc,0,70); a+=[(x,HD) for x in np.linspace(HW-rc,-(HW-rc),110)[:-1]]; a+=arc(-(HW-rc),HD-rc,math.pi/2,70); a+=[(-HW,y) for y in np.linspace(HD-rc,-HD+rc,n_side)[:-1]]; a+=arc(-(HW-rc),-HD+rc,math.pi,70); return np.array(a)
    O=outline(820,24); n=len(O); ang=np.arctan2(O[:,1],O[:,0]); circ=np.stack([np.cos(ang),np.sin(ang)],1); be=.55; rows=[]
    def inset(d):  # shrink outline towards centre by d
        s=np.array([(HW-d)/HW,(HD-d)/HD]); return O*s
    for t in np.linspace(0,1,8): rows.append((inset(be+(1-t)*1.0),0.))
    for t in np.linspace(0,math.pi/2,18)[1:]: rows.append((inset(be*(1-math.sin(t))),be*(1-math.cos(t))))
    for z in np.unique(np.concatenate([np.linspace(be,HT-be,200),np.linspace(2.7,5.3,580)]))[1:-1]: rows.append((O,z))
    for t in np.linspace(math.pi/2,0,22): rows.append((inset(be*(1-math.sin(t))),HT-be*(1-math.cos(t))))
    rn=.92; A=rows[-1][0]
    for t in np.linspace(0,1,26)[1:]: k=t; rows.append((A*(1-k)+circ*(rn+.25)*k,HT+.05*t))
    for t in np.linspace(0,math.pi/2,10)[1:]: rows.append((circ*(rn+.25*(1-math.sin(t))),HT+.05+.25*(1-math.cos(t))))
    for z in np.linspace(.35,.9,5): rows.append((circ*rn,HT+z))
    for k in (.6,.3,.02): rows.append((circ*rn*k,HT+.9))
    V=np.concatenate([np.concatenate([r,np.full((n,1),z)],1) for r,z in rows]); L=np.zeros(len(V))
    if letters:
        D_=cut(textmask()); front=(V[:,1]<-HD+.02)&(abs(V[:,0])<2.25); cx=700+(V[:,0]-NX)*NS; cy=690-(V[:,2]-NZ)*NS; L=np.where(front,map_coordinates(D_,[cy,cx],order=1,mode='constant',cval=-9),-9); st=os.environ.get('CUT','hy')
        if st=='v': V[:,1]+=np.clip(L,0,.2)*1.15
        elif st=='hy': V[:,1]+=.075*ss(0,.032,L)+np.clip(L-.02,0,.2)*.95   # a crisp polished shoulder, then two facets down to the centre line
        elif st=='flat': V[:,1]+=.13*ss(0,.045,L)
        else: V[:,1]-=.11*np.sqrt(np.clip(1-(1-np.clip(L/.085,0,1))**2,0,1))
        L=ss(-.004,.012,L)
    up=ss(HT-1.4,HT,V[:,2]); low=1-ss(1.4,5.2,V[:,2]); D=dustk*np.clip(.24+.75*up+.95*low,0,1.5); F=gridfaces(len(rows),n,True); parts.append(mesh('glass',V,F,[glass],attrs={'dust':D,'letter':0*L,'ink':0*L,'rim':0*L,'cut':L}))
    # raindrop heart
    VW=2.32; zb,ztip=2.15,7.55; th=np.linspace(0,math.pi,500); m=1.4; px=np.sin(th)*np.sin(th/2)**m; px=px/px.max()*VW; pz=zb+(ztip-zb)*(np.cos(th)+1)/2; pz=pz[::-1]; px=px[::-1]; bore=.17
    prof=lambda z:np.maximum(np.interp(z,pz,px),np.where(z>5.5,bore,0)); SQ=1.12/VW; nph=200; ph=np.linspace(0,2*math.pi,nph,endpoint=False)
    lev0=6.05; tx=math.tan(TILT); s=np.sin(np.linspace(0,math.pi/2,140))[:,None]; s=np.linspace(0,1,170)[:,None]; s=np.where(s<.25,s*s*2,s*1.1667-.1667); lv=np.full((1,nph),lev0)
    for _ in range(12): lv=lev0+prof(lv)*np.cos(ph)[None]*tx
    def ring(z): r=prof(z); return np.stack([r*np.cos(ph),r*np.sin(ph)*SQ,z],-1)
    Z=zb+s*(lv-zb); G=ring(Z); t=np.linspace(1,0.02,14)[:,None]; e=G[-1]; ce=np.array([0,0,lev0]); top=ce+(e[None]-ce)*t[...,None]; r_=np.linalg.norm((e-ce)[None]*t[...,None],axis=-1); top[...,2]+=.06*np.exp(-(1-t)*9)*1.0-.06; G[-1]=top[0]
    VV=np.concatenate([G,top[1:]]).reshape(-1,3); F=gridfaces(len(G)+13,nph,True); mi=np.repeat(np.arange(len(G)+12),nph)>=len(G)-1; parts.append(mesh('liquid',VV,F,[liq_side,liq_top],mi=mi))
    Zt=lv+np.linspace(0,1,90)[:,None]*(HT+.7-lv); A_=ring(Zt); A_[0]=top[0]; parts.append(mesh('air',A_.reshape(-1,3),gridfaces(90,nph,True),[air]))
    R=np.random.RandomState(3); v,f=ico(3); bub=[(R.uniform(-2.9,2.9),R.uniform(-1.3,1.3),R.uniform(.5,1.4),R.uniform(.02,.06)) for _ in range(16)]; 
    parts.append(mesh('bubbles',np.concatenate([v*b[3]+np.array(b[:3]) for b in bub]),np.concatenate([f+i*len(v) for i in range(len(bub))]),[air]))
    # brass collar, clay cap
    def lathe(name,P,mat,nn=160,disp=None):
        P=np.array(P); a=np.linspace(0,2*math.pi,nn,endpoint=False); r=P[:,0:1]*np.ones(nn); z=P[:,1:2]*np.ones(nn)
        if disp is not None: r=r+disp(a[None]*np.ones_like(r),z,r)
        parts.append(mesh(name,np.stack([r*np.cos(a),r*np.sin(a),z],-1).reshape(-1,3),gridfaces(len(P),nn,True),[mat]))
    z0=HT+.22; lathe('collar',[(.95,z0),(1.16,z0),(1.2,z0+.04),(1.2,z0+.34),(1.16,z0+.38),(.95,z0+.38)],brass)
    z1=z0+.40; hz=2.0; P=[(.02,z1),(.9,z1)]+[(1.42-.16*(1-math.sin(t)),z1+.16*(1-math.cos(t))) for t in np.linspace(0,math.pi/2,14)]+[(1.42+.10*math.sin(k*math.pi),z1+.16+k*(hz-.55)) for k in np.linspace(0,1,150)[1:]]+[(1.42-.4*(1-math.cos(t)),z1+hz-.39+.39*math.sin(t)) for t in np.linspace(0,math.pi/2,40)[1:]]+[(1.02*k,z1+hz+.03*(1-k)) for k in np.linspace(1,.01,50)[1:]]
    def dsp(a,z,r): 
        c=np.cos(a)*1.4; s=np.sin(a)*1.4; q=fbm(c*1.1+z*.9+5,s*1.1-z*.6+8,6,2,.58); ridge=.018*np.sin(z*9+5*fbm(c+3,s+z*.4,3,5)); pit=-.10*ss(.22,.36,fbm(c*3+z*2.3,s*3-z*1.7+20,3,4)); return ss(.1,1,r)*(.14*q+ridge+pit)
    lathe('cap',P,clay,420,dsp)
    for o in parts: o.parent=root
    c=card((0,1.32,4.0),(0,-10,4.0),1.75,GLOW); c.scale=(1.62,2.1,1); c.parent=root
    root.location=(BOT[0],BOT[1],-SINK); root.rotation_euler=(math.radians(-3),TILT,YAW); return root,parts
def clean(o,fn):
    """fn(local xyz)->0..1 keeps that much dust"""
    m=o.data; n=len(m.vertices); c=np.empty(n*3,np.float32); m.vertices.foreach_get('co',c); k=fn(c.reshape(-1,3)); 
    for a in('dust','letter'): v=np.empty(n,np.float32); at=m.attributes[a].data; at.foreach_get('value',v); at.foreach_set('value',(v*k).astype(np.float32))
# ---------- light and sky
def sky(sun_az=-19.,sun_el=11.,k=1.):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree; bg=N.nodes['Background']; tc=N.nodes.new('ShaderNodeTexCoord'); sp=N.nodes.new('ShaderNodeSeparateXYZ'); N.links.new(tc.outputs['Generated'],sp.inputs[0]); r=N.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.66,.40,.25,1); e[1].position=1; e[1].color=(.085,.10,.125,1)
    for p,c in ((.035,(.36,.26,.21,1)),(.085,(.095,.115,.145,1)),(.45,(.045,.068,.105,1))): x=e.new(p); x.color=c
    cn=N.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=3.2; cn.inputs['Detail'].default_value=7; mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.2); N.links.new(tc.outputs['Generated'],mp.inputs[0]); N.links.new(mp.outputs[0],cn.inputs['Vector']); q1=N.nodes.new('ShaderNodeMath'); q1.operation='MULTIPLY_ADD'; q1.inputs[1].default_value=.16; q1.inputs[2].default_value=-.08; N.links.new(cn.outputs[0],q1.inputs[0]); q2=N.nodes.new('ShaderNodeMath'); q2.operation='ADD'; N.links.new(q1.outputs[0],q2.inputs[0]); N.links.new(sp.outputs[2],q2.inputs[1]); N.links.new(q2.outputs[0],r.inputs[0]); az=math.radians(sun_az); el=math.radians(sun_el); sd=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))
    d=N.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.inputs[1].default_value=sd; N.links.new(tc.outputs['Generated'],d.inputs[0]); add=None; col=r.outputs[0]
    for pw,s,c in ((14,.55,(1,.50,.24,1)),(120,3.2,(1,.66,.36,1)),(2600,60.,(1,.80,.55,1))):
        m=N.nodes.new('ShaderNodeMath'); m.operation='POWER'; mm=N.nodes.new('ShaderNodeMath'); mm.operation='MAXIMUM'; mm.inputs[1].default_value=0; N.links.new(d.outputs['Value'],mm.inputs[0]); N.links.new(mm.outputs[0],m.inputs[0]); m.inputs[1].default_value=pw; v=N.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=[q*s for q in c[:3]]; N.links.new(m.outputs[0],v.inputs['Scale']); a=N.nodes.new('ShaderNodeVectorMath'); a.operation='ADD'; N.links.new(col,a.inputs[0]); N.links.new(v.outputs[0],a.inputs[1]); col=a.outputs[0]
    N.links.new(col,bg.inputs[0]); bg.inputs[1].default_value=.55*k
    L=bpy.data.lights.new('sun','SUN'); L.energy=5.2*k; L.color=(1,.68,.42); L.angle=math.radians(1.6); o=bpy.data.objects.new('sun',L); bpy.context.scene.collection.objects.link(o); o.rotation_euler=(-sd).to_track_quat('-Z','Y').to_euler(); return sd
def area(loc,to,size,power,col):
    L=bpy.data.lights.new('a','AREA'); L.shape='RECTANGLE'; L.size,L.size_y=size; L.energy=power; L.color=col; o=bpy.data.objects.new('a',L); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(p,q,lens,focus,N,roll=0.):
    cd=bpy.data.cameras.new('cam'); c=bpy.data.objects.new('cam',cd); s=bpy.context.scene; s.collection.objects.link(c); s.camera=c; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=lens; c.location=p; c.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cd.clip_start=.5; cd.clip_end=6000; cd.dof.use_dof=True; cd.dof.focus_distance=(Vector(focus)-Vector(p)).length; cd.dof.aperture_fstop=N/100.; return c
def setup(samples,scale,mist=400):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=14; c.diffuse_bounces=2; c.glossy_bounces=5; c.transmission_bounces=14; c.transparent_max_bounces=24; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.blur_glossy=.3
    r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=scale; r.use_motion_blur=False; r.film_transparent=False; s.view_settings.view_transform='Raw'; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'
def materials():
    am=(1.,.50,.10)
    return dict(earth=m_earth(),glass=m_glass('glass',1.5,dust=True,bump=.10),ls=m_glass('liq_side',1.36/1.5,(1.,.80,.48),vol=((1.,.46,.05),1.2)),lt=m_glass('liq_top',1.36,(1.,.85,.6),vol=((1.,.46,.05),1.2)),air=m_glass('air',1/1.5,(1,1,1)),clay=m_clay(),brass=m_simple('brass',(.62,.36,.14),.34,1.),water=m_glass('water',1.333,(.95,.93,.9)))

def card(loc,to,rad,k,col=(1,.74,.42)):
    """hidden glow card: only seen through glass, the way product photographers light liquid"""
    t=NT('card'); e=t.n('Emission'); e.inputs[0].default_value=(*col,1); tc=t.n('TexCoord'); g=t.n('TexGradient',gradient_type='SPHERICAL'); t.l(tc.outputs['Object'],g.inputs[0]); p=t.n('Math',operation='POWER'); p.inputs[1].default_value=1.4; t.l(g.outputs[1],p.inputs[0]); m=t.n('Math',operation='MULTIPLY'); m.inputs[1].default_value=k; t.l(p.outputs[0],m.inputs[0]); t.l(m.outputs[0],e.inputs[1]); tr=t.n('BsdfTransparent'); a=t.n('AddShader'); t.l(e.outputs[0],a.inputs[0]); t.l(tr.outputs[0],a.inputs[1]); t.l(a.outputs[0],t.out.inputs[0])
    o=mesh('card',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],[t.m]); o.scale=(rad,rad,rad); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False; return o

def mudsheet(root):
    """red mud caked on the front of the glass, over the engraved name. Returns its 'wash' socket: 0 = covered, about 1.6 = clean"""
    t=NT('mud'); tc=t.n('TexCoord'); am=t.n('Attribute',attribute_name='mud'); vw=t.n('Value'); mp=t.n('Mapping'); mp.inputs['Scale'].default_value=(1.35,1.,.55); mp.inputs['Location'].default_value=(3.1,0,1.7); t.l(tc.outputs['Object'],mp.inputs[0]); nm=t.n('TexNoise'); t.set(nm,Scale=1.05,Detail=8.,Roughness=.60); t.l(mp.outputs[0],nm.inputs['Vector']); n2=t.n('TexNoise'); t.set(n2,Scale=9.,Detail=8.,Roughness=.65); t.l(tc.outputs['Object'],n2.inputs['Vector'])
    z1=t.n('Math',operation='MULTIPLY_ADD'); z1.inputs[1].default_value=3.6; z1.inputs[2].default_value=-1.8; t.l(nm.outputs[0],z1.inputs[0]); z2=t.n('Math',operation='ADD'); t.l(z1.outputs[0],z2.inputs[0]); t.l(am.outputs['Fac'],z2.inputs[1]); z3=t.n('Math',operation='SUBTRACT'); t.l(z2.outputs[0],z3.inputs[0]); t.l(vw.outputs[0],z3.inputs[1]); z4=t.n('Math',operation='MULTIPLY',use_clamp=True); z4.inputs[1].default_value=5.; t.l(z3.outputs[0],z4.inputs[0]); gt=t.n('Math',operation='GREATER_THAN'); gt.inputs[1].default_value=.03; t.l(am.outputs['Fac'],gt.inputs[0]); z5=t.n('Math',operation='MULTIPLY'); t.l(z4.outputs[0],z5.inputs[0]); t.l(gt.outputs[0],z5.inputs[1])
    p=t.n('BsdfPrincipled'); t.set(p,Roughness=.40,Specular_IOR_Level=.5); rm=t.n('ValToRGB'); e=rm.color_ramp.elements; e[0].position=.32; e[0].color=(.13,.032,.012,1); e[1].position=.68; e[1].color=(.42,.135,.055,1); t.l(n2.outputs[0],rm.inputs[0]); t.l(rm.outputs[0],p.inputs['Base Color']); h=t.n('Math',operation='MULTIPLY_ADD'); h.inputs[1].default_value=.35; t.l(n2.outputs[0],h.inputs[0]); t.l(z4.outputs[0],h.inputs[2]); b=t.n('Bump'); t.set(b,Strength=.9,Distance=.14); t.l(h.outputs[0],b.inputs['Height']); t.l(b.outputs[0],p.inputs['Normal'])
    tr=t.n('BsdfTransparent'); mx=t.n('MixShader'); t.l(z5.outputs[0],mx.inputs[0]); t.l(tr.outputs[0],mx.inputs[1]); t.l(p.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],t.out.inputs[0])
    x=np.linspace(-2.15,2.15,95); z=np.linspace(1.2,6.6,115); Z,X=np.meshgrid(z,x,indexing='ij'); A=np.exp(-(X/2.12)**6-((Z-3.65)/1.7)**4); o=mesh('mud',np.stack([X,np.full_like(X,-HD-.03),Z],-1).reshape(-1,3),gridfaces(115,95),[t.m],attrs={'mud':A}); o.parent=root; return vw.outputs[0]
