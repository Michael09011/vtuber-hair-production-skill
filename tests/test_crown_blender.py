"""Synthetic source mesh audit: reversed face, UV collapse, wrap seam.
Run via blender -b -Y --python-exit-code 1 -P ...; no model assets."""
import bpy as b
from pathlib import Path
import runpy
ns=runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/crown_diagnostics.py'))
mesh_metrics=ns['mesh_metrics']
b.ops.wm.read_factory_settings(use_empty=True)
mesh=b.data.meshes.new('SyntheticFlow')
# Two coplanar quads sharing edge 1--4; second polygon has opposite normal.
mesh.from_pydata([(0,0,0),(1,0,0),(2,0,0),(0,1,0),(1,1,0),(2,1,0)],[],
                  [(0,1,4,3),(1,4,5,2)])
mesh.update()
o=b.data.objects.new('SyntheticFlow',mesh);b.context.scene.collection.objects.link(o)
uv=mesh.uv_layers.new(name='Flow')
# Second face collapsed UV, leaking at shared geometric edge.
for p in mesh.polygons:
    for l in p.loop_indices:
        v=mesh.vertices[mesh.loops[l].vertex_index].co
        uv.data[l].uv=(v.x,v.y) if p.index==0 else (3,3)
m=mesh_metrics(o,1e-12,1e-8,True)
assert m['same_winding_shared_edges']==1,m
assert m['nonmanifold_gt2_face_edges']==0,m
assert m['open_boundary_edges']==6,m
assert m['degenerate_world_triangles']==0,m
assert m['degenerate_uv_triangles']==2,m
assert m['nondegenerate_world_but_singular_uv_triangles']==2,m
assert m['raw_uv_seam_shared_edges']==1,m
assert m['dihedral_deg']['max']>179,m
assert m['nonadjacent_bvh_overlap_candidates']==0,m
print('Synthetic source mesh winding + degenerate UV + open boundary + seam checks passed')
