# Native VRoid preset transfer — verified workflow and failure gates
Observed with VRoid Studio 2.18.1 on macOS, Blender 4.3.2 and VRM Add-on 4.10.8, three-vrm 3.7.0. The case is experimental, not a complete fit or broadcast-quality proof.

- Save a separate editable donor before changing presets. Choosing a standalone front-hair preset may remove an overall hairstyle's rear hair: inspect real profile, rear and crown before export, not just front. Select a compatible independent rear group, check intersections/coverage and save another checkpoint. This corrected an actual missing rear in the first exported donor. Check exported VRM again; editor screenshots alone are insufficient.
- Clothing presets and width adjustments can establish an editable design direction quickly when the brief permits, but do not call plain trousers cargo pants or assume donor garments fit the target body. Preserve the source rig, then evaluate target skin and clothing together from every angle and animated poses.
- When importing only donor components, explicitly match humanoid joints and coordinate transforms. Check joint rest positions, root offsets, inverse bind matrices and spring collider local offsets in target coordinates. Retain original face morph data and mappings as well as original body vertex/skin data; compare actual buffer/accessor bytes and expression outputs, not object names alone. If using two skins sharing a skeleton, verify the importing app produces the intended armature and preserves weights.
- Donor vertices that were safe on the donor head may penetrate a different target head. Root overlap into scalp may be intentional; separate it from facial/neck/garment penetrations and inspect rendered deformation. BVH triangle-pair count is a detection signal, not penetration depth. A lower runtime residual count does not establish improvement if the maximum depth or excursion increases. Avoid silent body clipping masks or changes to frozen data.
- Actual MToon renders, neutral silhouettes and target-body collision tests are mandatory gate checks. Keep failed initial versions as separate experiments. A native-editor success does not establish production-ready fit.
- Check target model rights and original VRM metadata before any export or distribution. Donor preset permissions do not grant rights to the target. No external private source assets are bundled in this skill.

Official documentation:
https://vroid.pixiv.help/hc/en-us/articles/900005678786-How-do-I-customize-hairstyles
https://vroid.pixiv.help/hc/en-us/articles/4405086656153-How-to-model-hair-easily
https://vroid.pixiv.help/hc/en-us/articles/360013209794-How-to-change-a-hair-part
https://vroid.pixiv.help/hc/en-us/articles/360012340534-Clothing-Editor
https://vroid.pixiv.help/hc/en-us/articles/900006910023-I-want-to-edit-hair-bounce
https://vroid.pixiv.help/hc/en-us/articles/4405813333657-Can-I-use-the-models-created-with-VRoid-Studio-Stable-Ver-for-commercial-purposes
