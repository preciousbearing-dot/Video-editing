import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy, world as W
out,scale,samp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); W.setup(samp,scale); M=W.materials(); W.sky(); W.ground(M['earth']); W.scatter(M['earth']); W.bottle([M[k] for k in('glass','ls','lt','air','clay','brass')])
W.area((14,9,9),(0,0,4),(3,14),9000,(1,.72,.45)); W.area((-13,-16,12),(0,0,4),(12,12),2600,(.75,.82,1)); W.camera((-3,-40,7.6),(0,0,3.8),85,(0,-1.7,4),11)
print('built',time.time()-t); bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True); print('done',time.time()-t)
