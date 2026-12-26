import assert from 'node:assert/strict';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {withDiagnosticMaterials,MODES} from '../scripts/runtime_material_isolation.mjs';
// Point to installed, pinned dependencies rather than installing anything.
const modules=process.env.THREE_RUNTIME_MODULES;
if(!modules) throw new Error('Set THREE_RUNTIME_MODULES to pinned node_modules');
const T=await import(pathToFileURL(path.resolve(modules,'three/build/three.module.js')));
const {MToonMaterial}=await import(pathToFileURL(path.resolve(modules,'@pixiv/three-vrm/lib/three-vrm.module.js')));
const root=new T.Group();
const mat=new MToonMaterial({});
const tex=new T.Texture();
mat.map=tex;
const mesh=new T.Mesh(new T.PlaneGeometry(),mat);
mesh.name='SyntheticHair';
root.add(mesh);
const bodymat=new T.MeshStandardMaterial();
const body=new T.Mesh(new T.PlaneGeometry(),bodymat);
body.name='SyntheticBody';
root.add(body);
for(const mode of MODES) {
  const report=await withDiagnosticMaterials(T,root,m=>m.name.endsWith('Hair'),mode,async report=>{
    assert.deepEqual(report.meshes,['SyntheticHair']);
    assert.equal(body.material,bodymat);
    if(mode==='actual') assert.equal(mesh.material,mat);
    else assert.notEqual(mesh.material,mat);
    if(mode==='plain-mtoon'){
      assert.equal(mesh.material.map,null);
      assert.equal(mat.map,tex);
      assert.deepEqual(report.unsupported,[]);
    }
    return report;
  });
  assert.equal(mesh.material,mat);
  assert.equal(mat.map,tex);
  assert.equal(report.mode,mode);
}
await assert.rejects(
  withDiagnosticMaterials(T,root,m=>m.name.endsWith('Hair'),'wire',()=>{throw Error('renderer failed')}),
  /renderer failed/
);
assert.equal(mesh.material,mat);
await assert.rejects(withDiagnosticMaterials(T,root,()=>false,'normal',()=>{}),/No matching/);
console.log('Six material modes, actual MToon clone, selection, no source mutation, exception restoration passed');
