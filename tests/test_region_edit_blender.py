import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from region_edit import proportional_translate
bpy.ops.mesh.primitive_grid_add(x_subdivisions=18,y_subdivisions=18,size=1)
o=bpy.context.object;idx=min(range(len(o.data.vertices)),key=lambda i:o.data.vertices[i].co.length)
r=proportional_translate(o,[idx],(.01,0,0),.18,60)
assert r['selected']==1 and 0<r['affected']<60
print('REGION_EDIT_PASS',r)
