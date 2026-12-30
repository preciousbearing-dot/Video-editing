import bpy,sys,math; sys.path.insert(0,'.'); import world as W; from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; W.materials(); W.load_car(); c=s.collection
for i,k in enumerate(['hero','cop','danfo','sedan_0','truck']): W.Car(k,c).root.location=(i*3.2-6.4,0,0)
bpy.ops.mesh.primitive_plane_add(size=60); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1)
W.light('AREA',(0,-2,9),1500,(1,1,1),size=8); s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.view_settings.view_transform='AgX'
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); c.objects.link(co); s.camera=co; cam.lens=32; s.render.resolution_x=1100; s.render.resolution_y=500
for i,p in enumerate([(-7,13,4),(-7,-13,4)]):
    co.location=p; co.rotation_euler=(Vector((0,0,.8))-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/home/claude/c{i}.png'; bpy.ops.render.render(write_still=True)
