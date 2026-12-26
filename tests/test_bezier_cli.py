"""Headless CLI integration: source archive unchanged, reopened result and report."""
import hashlib
import json
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

B=os.environ.get('BLENDER_BIN') or shutil.which('blender')
if not B:raise RuntimeError('Set BLENDER_BIN or install Blender')
ROOT=Path(__file__).resolve().parents[1]
BASE=[B,'-b','-Y','--python-exit-code','1']
def run(*arg,check=True):
    r=subprocess.run([*BASE,*arg],capture_output=True,text=True,check=False)
    if check and r.returncode:
        print(r.stdout);print(r.stderr)
        raise AssertionError(f'Blender failed ({r.returncode})')
    return r
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as d:
    d=Path(d); source=d/'fixture.blend'; output=d/'review.blend'; report=d/'review.json'
    run('--python-expr',f"import bpy as b; b.ops.wm.read_factory_settings(use_empty=True); b.ops.mesh.primitive_cube_add(); b.context.object.name='Frozen'; b.ops.wm.save_as_mainfile(filepath={str(source)!r})")
    before=digest(source)
    cmd=['-P',str(ROOT/'scripts/bezier_loft.py'),'--','--guides',str(ROOT/'tests/bezier-guide-fixture.json'),
         '--source',str(source),'--output',str(output),'--report',str(report),'--editable-curves']
    run(*cmd)
    assert digest(source)==before
    assert output.exists() and report.exists()
    info=json.loads(report.read_text())
    assert len(info['guides'])==3
    assert {q['layer'] for q in info['guides']}=={'primary','secondary','tertiary'}
    expr="""import bpy as b
b.ops.wm.open_mainfile(filepath=OUTPUT)
assert b.data.objects['Frozen'].type=='MESH'
assert len(b.data.objects['Frozen'].data.vertices)==8
assert all(b.data.objects['Synthetic'+x].type=='MESH' for x in ('Primary','Secondary','Tertiary'))
assert all(b.data.objects['Synthetic'+x+'_GUIDE'].hide_render for x in ('Primary','Secondary','Tertiary'))
assert b.data.collections['AuthoredHair_CONSTRUCTION'].hide_render
assert all(x in b.data.collections for x in ('AuthoredHair_primary','AuthoredHair_secondary','AuthoredHair_tertiary'))
print('Re-opened all three meshes and construction guides; frozen fixture preserved')
""".replace('OUTPUT',repr(str(output)))
    r=run('--python-expr',expr)
    assert 'Re-opened all three meshes' in r.stdout
    old_output=digest(output); old_report=digest(report)
    refused=run(*cmd,check=False)
    combined=refused.stdout+refused.stderr
    assert 'Refusing to overwrite' in combined,combined
    assert digest(output)==old_output and digest(report)==old_report and digest(source)==before
print('Actual headless source-copy CLI, reopened Blender with construction curves, report and output overwrite refusal passed')
