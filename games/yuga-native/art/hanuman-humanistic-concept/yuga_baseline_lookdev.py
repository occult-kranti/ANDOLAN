"""Add editable portrait lookdev to a pinned YUGA studio *copy* in Blender 4.3.2."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--out', required=True, type=Path)
p.add_argument('--samples', default=24, type=int)
p.add_argument('--size', default=720, type=int)
p.add_argument('--render', choices=('none','portrait','both'),default='both')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
source=Path(bpy.data.filepath).resolve()
a.out.mkdir(parents=True,exist_ok=True)
out=a.out.resolve()
dest=out/'YUGA-Hanuman-Existing-Rig-Lookdev.blend'
if dest.exists() or not 4<=a.samples<=128 or not 400<=a.size<=1680:
    p.error('Use a fresh destination and a bounded render size/samples.')
with source.open('rb') as f:
    sha=hashlib.file_digest(f,'sha256').hexdigest()
if sha!='f0fc5798d7cfec0afc2ae084b8b8f5a76950ad94bcc1ec9f89fbc24f5952e7b0':
    p.error('Input differs from the pinned studio source.')
s=bpy.context.scene
s.frame_set(1)
hero=bpy.data.objects['Hanuman skinned hero']
rig=bpy.data.objects['YugaHeroRig']
original=(len(hero.data.vertices),len(hero.data.polygons),len(rig.data.bones),len(bpy.data.actions))
for o in s.objects:
    if o.type in {'LIGHT','MESH','CURVES','CURVE','VOLUME'} and o!=hero:
        o.hide_render=True

collection=bpy.data.collections.new('Hanuman | Physical portrait study')
s.collection.children.link(collection)
def link(o):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection.objects.link(o)
    return o
def aim(o, target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(name,location,target,lens):
    d=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,d)
    collection.objects.link(o); o.location=location; aim(o,target); d.lens=lens
    return o
def area(name,loc,target,power,rgb,size):
    d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d)
    collection.objects.link(o);o.location=loc;aim(o,target);d.energy=power;d.color=rgb;d.size=size
portrait=camera('Portrait | 85mm',(-.82,-2.77,1.90),(0,-.08,1.70),85)
full=camera('Character | 64mm',(-2.10,-4.83,2.23),(.05,-.09,1.09),64)
area('Key | soft ivory',(-2.4,-2.7,3.3),(0,0,1.45),470,(1,.85,.71),2.2)
area('Fill | blue-gray',(2.7,-2.2,2.4),(0,0,1.38),240,(.53,.70,1),2.8)
area('Rim | copper',(.65,2.3,2.8),(0,0,1.65),510,(1,.50,.26),1.5)
area('Eye | softbox',(-.25,-2.6,2.1),(0,0,1.77),32,(.88,.94,1),.62)
profile=[(-35,-.013)]
for i in range(23):
    theta=math.pi/2*i/22
    profile.append((2.0+3*math.sin(theta),2.987-3*math.cos(theta)))
profile.append((5,20))
stage=bpy.data.meshes.new('Sweep geometry')
stage.from_pydata([(x,y,z) for y,z in profile for x in (-25,25)],[],
                  [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(profile)-1)])
for f in stage.polygons:f.use_smooth=True
floor=bpy.data.objects.new('Seamless matte cyclorama',stage);collection.objects.link(floor)
m=bpy.data.materials.new('Slate | charcoal');m.diffuse_color=(.019,.030,.047,1);m.use_nodes=True
brdf=m.node_tree.nodes.get('Principled BSDF');brdf.inputs['Base Color'].default_value=m.diffuse_color;brdf.inputs['Roughness'].default_value=.94
floor.data.materials.append(m)
# Preserve original materials by assigning copies only in this portrait asset.
for slot in hero.material_slots:
    m=slot.material
    if not m or not m.use_nodes:
        continue
    name=m.name.lower()
    pnode=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if pnode is None: continue
    if not any(k in name for k in ('anatomy','inner skin','sclera','iris','hair','fur','brass','armor','drapery')): continue
    m=m.copy();slot.material=m;m.name += ' | Portrait'
    nodes,links=m.node_tree.nodes,m.node_tree.links
    pnode=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    def tune(key,v):
        q=pnode.inputs.get(key)
        if q and not q.is_linked:q.default_value=v
    if 'anatomy' in name or 'inner skin' in name:
        tune('Subsurface Weight',.10);tune('Subsurface Scale',.038)
        tune('Roughness',.54);tune('Specular IOR Level',.32)
        tex=nodes.new('ShaderNodeTexNoise');tex.label='Fine, procedural skin breakup';tex.location=(-640,-520)
        tex.inputs['Scale'].default_value=580;tex.inputs['Detail'].default_value=2
        coord=nodes.new('ShaderNodeTexCoord');coord.location=(-860,-520);links.new(coord.outputs['Object'],tex.inputs['Vector'])
        bump=nodes.new('ShaderNodeBump');bump.label='Additional portrait microdetail';bump.location=(-290,-500)
        bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.0021
        norm=pnode.inputs['Normal']
        if norm.is_linked: links.new(norm.links[0].from_socket,bump.inputs['Normal'])
        links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],norm)
    if 'drapery' in name: tune('Sheen Weight',.18)
    if 'fur' in name or 'hair' in name: tune('Anisotropic IOR Level',.23)
    if 'brass' in name or 'armor' in name: tune('Coat Weight',.09)
    if 'iris' in name or 'sclera' in name: tune('Roughness',.24)
s.world=bpy.data.worlds.new('Portrait | low ambient')
s.world.use_nodes=True
w=s.world.node_tree.nodes.get('Background')
w.inputs['Color'].default_value=(.095,.12,.17,1);w.inputs['Strength'].default_value=.27
s.render.engine='CYCLES';s.cycles.samples=a.samples;s.cycles.use_denoising=False;s.cycles.max_bounces=6
s.render.resolution_x=a.size;s.render.resolution_y=round(a.size*1.15);s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.view_settings.view_transform='AgX'
s.camera=portrait
s.render.filepath='//YUGA-Hanuman-Rig-Portrait.png'
s['Hanuman source SHA256']=sha;s['Scope']='Presentation and material study. Existing skeleton and topology unchanged. No game override.'
after=(len(hero.data.vertices),len(hero.data.polygons),len(rig.data.bones),len(bpy.data.actions))
if after != original: raise RuntimeError('Unexpected geometry/rig/action count change.')
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
if a.render!='none':
    s.render.filepath=str(out/'YUGA-Hanuman-Rig-Portrait.png')
    bpy.ops.render.render(write_still=True)
if a.render=='both':
    s.camera=full
    s.render.filepath=str(out/'YUGA-Hanuman-Rig-Full.png')
    bpy.ops.render.render(write_still=True)
(out/'lookdev-receipt.json').write_text(json.dumps(dict(
 source_sha256=sha, blender=bpy.app.version_string, vertices=after[0], polygons=after[1], bones=after[2], action_datablocks=after[3],
 packed_images=sum(bool(i.packed_file) for i in bpy.data.images), external_libraries=len(bpy.data.libraries),
 renders=a.render, cycles_samples=a.samples, width=a.size, height=round(a.size*1.15),
 limitations='No change to topology or skeleton; no gameplay import or acceptance asserted.'), indent=2)+'\n')
