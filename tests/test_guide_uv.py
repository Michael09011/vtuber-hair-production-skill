"""Actual Blender regression for generated guide caps and longitudinal wall UV."""
import bpy as b, runpy, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
loft=runpy.run_path(str(root/'scripts/guide_loft.py'))['loft']
audit=runpy.run_path(str(root/'scripts/crown_diagnostics.py'))['mesh_metrics']
b.ops.wm.read_factory_settings(use_empty=True)
for guide in json.loads((root/'tests/synthetic-guides.json').read_text()):
    o=loft(**guide)
    m=audit(o,1e-12,1e-10,True)
    assert m['same_winding_shared_edges']==0,m
    assert m['open_boundary_edges']==0,m
    assert m['nonmanifold_gt2_face_edges']==0,m
    assert m['degenerate_world_triangles']==0,m
    assert m['nondegenerate_world_but_singular_uv_triangles']==0,m
    assert m['nonadjacent_bvh_overlap_candidates']==0,m
    # Cap and wall UV islands intentionally split.
    assert m['raw_uv_seam_shared_edges']>0,m
    wall_uv=[o.data.uv_layers.active.data[l].uv.y for p in o.data.polygons[:-2] for l in p.loop_indices]
    assert min(wall_uv)>.099 and max(wall_uv)<.901,wall_uv
print('Two tapered closed guide lofts: cap islands, valid wall UVs, winding/area/adjacency passed')
