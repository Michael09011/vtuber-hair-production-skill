"""Standalone native Blender cubic-guide profile PoC, no external code/character assets.
Produces new editable mesh objects in a NEW scene, never replaces an existing .blend.
"""
import argparse,json,math,sys
from pathlib import Path
import bpy as b
from mathutils import Vector
from mathutils.geometry import interpolate_bezier
def loft(name,points,start_width,mid_width,end_width,depth,steps,sections,up,cap_uv_atlas=True):
 assert len(points)==4 and steps>=8 and sections>=6 and min(start_width,mid_width,end_width,depth)>0
 ps=interpolate_bezier(*(Vector(p) for p in points),steps+1)
 vv=[];uv=[];faces=[];previous=None
 for i,p in enumerate(ps):
  t=i/steps;d=(ps[min(steps,i+1)]-ps[max(0,i-1)]).normalized()
  axis=Vector(up)-d*Vector(up).dot(d) if previous is None else previous-d*previous.dot(d)
  if axis.length<1e-7:axis=d.cross(Vector((1,0,0))) if abs(d.x)<.8 else d.cross(Vector((0,1,0)))
  axis.normalize();previous=axis;normal=d.cross(axis).normalized()
  # variable taper, smooth midpoint; widths are half-widths
  if t<.5:f=t*2;f=f*f*(3-2*f);w=start_width*(1-f)+mid_width*f
  else:f=(t-.5)*2;f=f*f*(3-2*f);w=mid_width*(1-f)+end_width*f
  for j in range(sections):
   a=2*math.pi*j/sections
   vv.append(p+axis*(w*math.cos(a))+normal*(w*depth*math.sin(a)));uv.append((j/sections,t))
 for i in range(steps):
  for j in range(sections):faces.append((i*sections+j,i*sections+(j+1)%sections,(i+1)*sections+(j+1)%sections,(i+1)*sections+j))
 faces.extend([tuple(reversed(range(sections))),tuple(steps*sections+j for j in range(sections))])
 mesh=b.data.meshes.new(name);mesh.from_pydata(vv,[],faces);mesh.update()
 o=b.data.objects.new(name,mesh);b.context.scene.collection.objects.link(o)
 layer=mesh.uv_layers.new(name='Flow')
 for p in mesh.polygons:
  p.use_smooth=True
  if p.index>=steps*sections:
   # Each cap must have 2-D UV area and an independent loop island.
   # With atlas mode reserve V margins for cap disks; the wall occupies V=.1.. .9.
   # The optional legacy wall range keeps V=0..1 but can overlap disk islands.
   p.use_smooth=False
   top=p.index==steps*sections+1
   cy=.95 if top else .05
   for l in p.loop_indices:
    j=mesh.loops[l].vertex_index%sections
    a=2*math.pi*j/sections
    layer.data[l].uv=(.5+.04*math.cos(a), cy+.04*math.sin(a))
  else:
   coords=[uv[mesh.loops[l].vertex_index] for l in p.loop_indices]
   seam=max(u for u,v in coords)-min(u for u,v in coords)>.5
   for l,(u,v) in zip(p.loop_indices,coords):
    layer.data[l].uv=(u+1 if seam and u<.5 else u,.1+.8*v if cap_uv_atlas else v)
 assert all(p.area>1e-12 for p in mesh.polygons)
 return o
def main():
 p=argparse.ArgumentParser();p.add_argument('--guides',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 out=Path(a.output)
 if out.exists():raise SystemExit('Refusing to overwrite existing project')
 data=json.loads(Path(a.guides).read_text());assert 1<=len(data)<=100
 b.ops.wm.read_factory_settings(use_empty=True)
 for q in data:loft(**q)
 b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
 print('NEW_GUIDE_OBJECTS', len(data))
if __name__=='__main__':main()
