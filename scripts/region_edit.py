"""Blender local proportional edit on an explicit, existing mesh object.
Call with explicit vertex indices and small displacement, work on a copy.
Returns evidence and rejects edits exceeding the specified affected count.
"""
def proportional_translate(obj,indices,delta,radius,max_affected):
    import bpy,bmesh
    from mathutils import Vector
    if obj.type!='MESH' or obj.mode!='OBJECT':raise ValueError('expected object-mode mesh')
    if radius<=0 or not indices or max_affected<=0:raise ValueError('invalid region')
    if min(indices)<0 or max(indices)>=len(obj.data.vertices):raise ValueError('index outside mesh')
    before=[v.co.copy() for v in obj.data.vertices]
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.context.tool_settings.mesh_select_mode=(True,False,False)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='DESELECT')
    bm=bmesh.from_edit_mesh(obj.data);bm.verts.ensure_lookup_table()
    for i in set(indices):bm.verts[i].select_set(True)
    bm.select_flush_mode();selected=sum(v.select for v in bm.verts)
    bmesh.update_edit_mesh(obj.data)
    if selected!=len(set(indices)):
        bpy.ops.object.mode_set(mode='OBJECT');raise RuntimeError('selection mismatch')
    bpy.ops.transform.translate(value=delta,use_proportional_edit=True,proportional_edit_falloff='SMOOTH',proportional_size=radius,use_proportional_connected=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    distances=[(v.co-c).length for v,c in zip(obj.data.vertices,before)]
    affected=sum(d>1e-6 for d in distances)
    if not 0<affected<=max_affected:
        for v,c in zip(obj.data.vertices,before):v.co=c
        obj.data.update();raise RuntimeError(f'out-of-scope edit rolled back: {affected}')
    return {'selected':selected,'affected':affected,'max_displacement':max(distances)}
