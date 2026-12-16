import bpy, json,hashlib,sys
from pathlib import Path
f0,f1,out=sys.argv[sys.argv.index('--')+1:]
def digest(data):
 return hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()
def record(path):
 bpy.ops.wm.open_mainfile(filepath=path,use_scripts=False)
 m=bpy.data.objects['Hanuman skinned hero']; r=bpy.data.objects['YugaHeroRig']
 return dict(mesh=digest([[list(v.co),[[g.group,g.weight] for g in v.groups]] for v in m.data.vertices]),
     topology=digest([list(f.vertices) for f in m.data.polygons]),
     rig=digest([[b.name,b.parent.name if b.parent else None,[list(row) for row in b.matrix_local]] for b in r.data.bones]),
     actions=digest([[a.name,[[f.data_path,f.array_index,[list(k.co) for k in f.keyframe_points]] for f in a.fcurves]] for a in sorted(bpy.data.actions,key=lambda a:a.name)]),
     bone_count=len(r.data.bones), vertices=len(m.data.vertices), polygons=len(m.data.polygons), action_datablocks=len(bpy.data.actions),
     packed_images=sum(bool(i.packed_file) for i in bpy.data.images), external_libraries=len(bpy.data.libraries))
source=record(f0); result=record(f1)
assert source==result,(source,result)
Path(out).write_text(json.dumps(dict(same=True,**result,
 note='Hash match over mesh vertices, weights, polygons, rest bone hierarchy/matrices and action channel key coordinates. Not engine playback.'),indent=2)+'\n')
