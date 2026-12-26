"""Actual Blender adapter and topology test with purely synthetic guides."""
import bpy as b
from pathlib import Path
import runpy
root=Path(__file__).resolve().parents[1]
ns=runpy.run_path(str(root/'scripts/bezier_loft.py'))
audit=runpy.run_path(str(root/'scripts/crown_diagnostics.py'))['mesh_metrics']
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.mesh.primitive_cube_add()
frozen=b.context.object;frozen.name='FrozenSyntheticFixture'
snapshot=[tuple(v.co) for v in frozen.data.vertices]
for guide in ns['read_guides'](root/'tests/bezier-guide-fixture.json'):
    obj,data=ns['create_mesh_object'](guide)
    m=audit(obj,1e-13,1e-12,True)
    assert m['same_winding_shared_edges']==0,m
    assert m['open_boundary_edges']==0,m
    assert m['nonmanifold_gt2_face_edges']==0,m
    assert m['nonfinite_world_vertices']==0 and m['nonfinite_corner_normals']==0,m
    assert m['degenerate_world_triangles']==0,m
    assert m['nondegenerate_world_but_singular_uv_triangles']==0,m
    assert m['nonadjacent_bvh_overlap_candidates']==0,m
    assert len(obj.data.vertices)==len(data['vertices'])
    assert obj['hair_layer']==guide['layer']
    assert m['raw_uv_seam_shared_edges']>0,m
    assert all(not p.use_smooth for p in obj.data.polygons[-2:])
    curve=ns['create_editable_curve'](guide,b.context.scene.collection)
    assert curve.hide_render
    for q,k in zip(curve.data.splines[0].bezier_points,guide['knots']):
       assert all(abs(a-b)<1e-6 for a,b in zip(q.co,k['co']))
       assert all(abs(a-b)<1e-6 for a,b in zip(q.handle_left,k['handle_left']))
       assert all(abs(a-b)<1e-6 for a,b in zip(q.handle_right,k['handle_right']))
    try:ns['create_mesh_object'](guide)
    except ValueError as e:assert 'already exists' in str(e)
    else:raise AssertionError('duplicate input name must fail')
assert [tuple(v.co) for v in frozen.data.vertices]==snapshot
print('Actual Blender 3 handmade guide locks: closed/consistent topology, cap/flow UV, self-contact audit, editable handles, frozen fixture and duplicate name guards passed')
