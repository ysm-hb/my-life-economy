import bpy, math, random
from mathutils import Vector, Matrix, Euler
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,rough=.5,coat=0,sss=0,bump=0,scale=60,emit=0,metal=0,sssr=(1,.3,.2),noise=0,trans=0):
    m=D.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF')
    c=tuple(int(col[i:i+2],16)/255 for i in (1,3,5)); c=tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c)
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=sssr; b.inputs['Subsurface Scale'].default_value=.06
    b.inputs['Transmission Weight'].default_value=trans
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    if bump or noise:
        t=n.new('ShaderNodeTexCoord'); x=n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=6; l.new(t.outputs['Object'],x.inputs['Vector'])
        if bump:
            u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.02; l.new(x.outputs['Fac'],u.inputs['Height']); l.new(u.outputs['Normal'],b.inputs['Normal'])
        if noise:
            r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(*[v*(1-noise) for v in c],1); r.color_ramp.elements[1].color=(*[min(1,v*(1+noise*.6)) for v in c],1); l.new(x.outputs['Fac'],r.inputs['Fac']); l.new(r.outputs['Color'],b.inputs['Base Color'])
    return m
def add(o,parent=None,m=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def sphere_mesh(name='s',seg=32,rings=20):
    import bmesh; me=D.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=rings,radius=1); bm.to_mesh(me); bm.free(); me.shade_smooth(); return me
def ball(loc,sc,m,parent=None,rot=(0,0,0),seg=32):
    o=D.objects.new('ball',sphere_mesh(seg=seg,rings=max(8,seg*2//3))); o.location=loc; o.scale=sc if hasattr(sc,'__len__') else (sc,)*3; o.rotation_euler=rot; return add(o,parent,m)
def box(loc,size,m,parent=None,rot=(0,0,0),bev=.03):
    import bmesh; me=D.meshes.new('box'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts); bm.to_mesh(me); bm.free(); o=D.objects.new('box',me); o.location=loc; o.rotation_euler=rot; add(o,parent,m)
    if bev: v=o.modifiers.new('b','BEVEL'); v.width=bev; v.segments=4; v.limit_method='NONE'; me.shade_smooth()
    return o
def tube(pts,rad,m,parent=None,res=6):
    c=D.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=res; c.use_fill_caps=True; c.resolution_u=10; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=min(4,len(pts))
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=rad[i] if hasattr(rad,'__len__') else rad
    o=D.objects.new('tube',c); return add(o,parent,m)
def blob(parts,m,parent=None,voxel=.02,smooth=8,name='blob'):
    """둥근 덩어리들을 하나로 녹여 붙인다: ('e',중심,크기,회전) 타원, ('c',점들,굵기들) 줄기"""
    import numpy as np
    T=sphere_mesh(seg=20,rings=12); TV=np.array([v.co[:] for v in T.vertices]); TF=[tuple(p.vertices) for p in T.polygons]; V=[]; F=[]
    def ell(c,s,r=(0,0,0)):
        R=np.array(Euler(r).to_matrix()); k=len(V)*len(TV); V.append((TV*np.array(s))@R.T+np.array(c)); F.extend(tuple(i+k for i in f) for f in TF)
    for p in parts:
        if p[0]=='e': ell(p[1],p[2],p[3] if len(p)>3 else (0,0,0))
        else:
            P=[Vector(q) for q in p[1]]; R=p[2]
            for i in range(len(P)-1):
                n=max(2,int((P[i+1]-P[i]).length/(min(R[i],R[i+1])*.35)))
                for k in range(n+1): t=k/n; r=R[i]*(1-t)+R[i+1]*t; ell(P[i].lerp(P[i+1],t),(r,r,r))
    me=D.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],F); o=D.objects.new(name,me); add(o,parent,m)
    v=o.modifiers.new('r','REMESH'); v.mode='VOXEL'; v.voxel_size=voxel; v.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.6; s.iterations=smooth; return o
def empty(loc=(0,0,0),parent=None,rot=(0,0,0)):
    o=D.objects.new('e',None); o.location=loc; o.rotation_euler=rot; return add(o,parent)
def light(kind,loc,to,power,col,size=1,parent=None):
    l=D.lights.new('l',kind); l.energy=power; l.color=col
    if kind=='AREA': l.size=size
    elif kind in('SPOT','POINT'): l.shadow_soft_size=size
    o=D.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return add(o,parent)
def camera(loc,to,lens,fstop=2.2,focus=None):
    c=D.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=D.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); add(o); bpy.context.scene.camera=o
    c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(to)-Vector(loc)).length; return o
def render(path,w=1080,h=1920,spp=64,pct=100):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=3; s.cycles.glossy_bounces=3; s.cycles.sample_clamp_indirect=4
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=pct; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=94; s.render.filepath=path; bpy.ops.render.render(write_still=True)
