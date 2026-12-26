/** Reusable material isolation for a loaded, locally rendered three-vrm avatar.
 * Caller supplies its pinned THREE instance and hair-only mesh selector.
 * No network access, file IO, camera or pose changes. Always restores materials.
 */
export const MODES = ['actual', 'plain-mtoon', 'lambert', 'normal', 'flat', 'wire'];

export async function withDiagnosticMaterials(THREE, root, select, mode, render, opt = {}) {
  if (!MODES.includes(mode)) throw new Error('Unknown diagnosis mode: ' + mode);
  const replacements = [];
  const allocated = new Set();
  const baseColor = opt.baseColor ?? 0x626c84;
  const shadeColor = opt.shadeColor ?? 0x3e475e;
  const unsupported = [];
  const convert = (mat, mesh) => {
    if (!mat) return mat;
    if (mode === 'actual') return mat;
    let replacement;
    // Preserve original face culling unless this is explicitly a two-sided diagnostic.
    const side = opt.doubleSide ? THREE.DoubleSide : mat.side;
    if (mode === 'plain-mtoon') {
      // A texture-free clone retaining MToon lighting logic.
      if (!mat.isMToonMaterial && mat.type !== 'MToonMaterial') {
        unsupported.push({mesh: mesh.name, material: mat.name, type: mat.type});
        return mat;
      }
      replacement = mat.clone();
      for (const key of [
        'map','normalMap','shadeMultiplyTexture','matcapTexture','rimMultiplyTexture',
        'shadingShiftTexture','emissiveMap','uvAnimationMaskTexture','outlineWidthMultiplyTexture'
      ]) {
        if (key in replacement) replacement[key] = null;
      }
      replacement.color?.setHex(baseColor);
      replacement.shadeColorFactor?.setHex(shadeColor);
      replacement.side = side;
      replacement.needsUpdate = true;
    } else if (mode === 'normal') {
      replacement = new THREE.MeshNormalMaterial({side, flatShading: false});
    } else if (mode === 'lambert') {
      replacement = new THREE.MeshLambertMaterial({color:baseColor,side});
    } else if (mode === 'flat') {
      replacement = new THREE.MeshBasicMaterial({color:baseColor,side});
    } else {
      replacement = new THREE.MeshBasicMaterial({color:0xc2eaff,wireframe:true,side});
    }
    allocated.add(replacement);
    return replacement;
  };
  try {
    root.traverse(mesh => {
      if (!mesh.isMesh || !select(mesh)) return;
      const original = mesh.material;
      replacements.push({mesh,original});
      const converted = [original].flat().map(mat => convert(mat,mesh));
      mesh.material = Array.isArray(original) ? converted : converted[0];
    });
    if (!replacements.length) throw new Error('No matching mesh for diagnostic');
    return await render({
      mode, meshes: replacements.map(x=>x.mesh.name), unsupported,
      note: 'Material-only diagnostic. Removed alpha maps may expose cutout geometry; face culling retained by default. Pose/camera must be held fixed by caller. Normal channel is display encoding, not numerical vectors.'
    });
  } finally {
    for (const {mesh,original} of replacements) mesh.material = original;
    for (const material of allocated) material.dispose();
  }
}
