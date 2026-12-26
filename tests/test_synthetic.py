"""Synthetic fixture only; no licensed character assets. Run with Blender -b -Y."""
import bpy as b,tempfile,runpy,sys
from pathlib import Path
script=Path(__file__).resolve().parents[1]/'scripts/frozen_audit.py'
ns=runpy.run_path(str(script));snapshot=ns['snapshot']
with tempfile.TemporaryDirectory() as d:
 d=Path(d);b.ops.wm.read_factory_settings(use_empty=True);b.ops.mesh.primitive_cube_add()
 o=b.context.object;o.name='Frozen';o.shape_key_add(name='Basis');o.shape_key_add(name='Smile')
 b.ops.wm.save_as_mainfile(filepath=str(d/'a.blend'));b.ops.mesh.primitive_uv_sphere_add();b.context.object.name='EditableHair'
 b.ops.wm.save_as_mainfile(filepath=str(d/'b.blend'))
 assert snapshot(d/'a.blend',['Frozen'],[])==snapshot(d/'b.blend',['Frozen'],[])
 b.data.objects['Frozen'].data.vertices[0].co.x+=.2;b.ops.wm.save_as_mainfile(filepath=str(d/'c.blend'))
 assert snapshot(d/'a.blend',['Frozen'],[])!=snapshot(d/'c.blend',['Frozen'],[])
print('Synthetic unchanged-hair-only and frozen-data mutation cases passed')
