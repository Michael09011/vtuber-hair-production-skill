"""Compare explicit frozen Blender meshes and armature rest data. Run with blender -b -Y."""
import bpy,sys,argparse,json,hashlib,math
from pathlib import Path
def digest(v):
 return hashlib.sha256(repr(v).encode()).hexdigest()
def material(m,allowed):
 if not m:return None
 if m.name in allowed:return ('hair-only-allowed',m.name)
 if not m.node_tree:return (m.name,tuple(m.diffuse_color))
 n=[]
 for node in m.node_tree.nodes:
  inp=[]
  for i in node.inputs:
   if hasattr(i,'default_value'):
    v=i.default_value
    try:v=tuple(v)
    except TypeError:pass
    inp.append((i.identifier,str(v)))
  im=getattr(node,'image',None)
  info=None
  if im:info=(im.name,hashlib.sha256(im.packed_file.data).hexdigest() if im.packed_file else ('external-unverified',im.filepath))
  n.append((node.name,node.bl_idname,inp,info))
 links=[(x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier) for x in m.node_tree.links]
 return (m.name,digest((n,links)))
def snapshot(path, frozen, allowed):
 bpy.ops.wm.open_mainfile(filepath=str(path))
 report={}
 for name in frozen:
  o=bpy.data.objects.get(name)
  if not o or o.type!='MESH':raise SystemExit('Missing frozen mesh: '+name)
  m=o.data
  report[name]={
   'coords':digest([tuple(v.co) for v in m.vertices]),
   'normals':digest([tuple(v.normal) for v in m.vertices]),
   'topology':digest([tuple(p.vertices) for p in m.polygons]),
   'material_indices':digest([p.material_index for p in m.polygons]),
   'UV':digest([[(l.uv.x,l.uv.y) for l in u.data] for u in m.uv_layers]),
   'weight_groups':digest([g.name for g in o.vertex_groups]),
   'weights':digest([[(g.group,g.weight) for g in v.groups] for v in m.vertices]),
   'keys':digest([(k.name,k.relative_key.name,k.slider_min,k.slider_max,k.value,[tuple(p.co) for p in k.data]) for k in m.shape_keys.key_blocks] if m.shape_keys else []),
   'transform':digest([tuple(v) for v in o.matrix_world]),
   'materials':digest([material(m,allowed) for m in o.data.materials])
  }
 report['armature_rest']=digest([(o.name,[tuple(v) for v in o.matrix_world],[(k.name,k.parent.name if k.parent else None,[tuple(v) for v in k.matrix_local]) for k in o.data.bones]) for o in bpy.context.scene.objects if o.type=='ARMATURE'])
 report['actions']=digest([(a.name,tuple(a.frame_range),[(f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right)) for k in f.keyframe_points]) for f in a.fcurves]) for a in bpy.data.actions])
 return report
def main():
 p=argparse.ArgumentParser();p.add_argument('--before',required=True);p.add_argument('--after',required=True);p.add_argument('--frozen',nargs='+',required=True);p.add_argument('--hair-material',action='append',default=[]);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 x=snapshot(a.before,a.frozen,a.hair_material);y=snapshot(a.after,a.frozen,a.hair_material)
 checks={k:({q:v==y[k][q] for q,v in z.items()} if isinstance(z,dict) else z==y[k]) for k,z in x.items()}
 ok=all(all(v.values()) if isinstance(v,dict) else v for v in checks.values())
 r={'passed':ok,'checks':checks,'source':x,'output':y,'allowed_hair_materials':a.hair_material}
 Path(a.output).write_text(json.dumps(r,indent=2));print(json.dumps({'passed':ok,'checks':checks},indent=2))
 if not ok:raise SystemExit(1)
if __name__=='__main__':main()
