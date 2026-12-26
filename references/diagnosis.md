# Diagnose the cause before rebuilding the crown
Use when a radial, V-shaped, seam, scalp gap, or scale artifact survives an otherwise successful export. Establish the neutral camera, head width in one coordinate frame, actual root correspondence, expression, lighting, resolution, and version hashes before doing experiments. A preview may expose a symptom; the same view across controlled passes is how to locate the cause.

## Material/geometry isolation ladder

Render the same neutral top, front-side, rear-high and both profiles, changing *only* the selected hair materials in the VRM runtime at first.

| Pass | What is kept / changed | Interpret |
|---|---|---|
| Original MToon | Existing geometry, skin, source material, textures | Reproduce defect under actual avatar renderer. |
| Flat unlit, uniform color | Same geometry/pose/face culling; no texture or lighting | Reveals silhouette/gaps, but overlapping same-color plates can disappear. |
| Texture-free MToon | Clone MToon, remove texture inputs, neutral base/shade color, retain shading logic | If the repeated mark mostly disappears, material/UV/texture dominates. Does not prove the silhouette or geometry is good. |
| Uniform Lambert | Same geometry, uniform diffuse light | Shape and lighting response; compare with MToon, not substitutes. |
| Normal display | Replace with normal material; same normals/pose | Unexpected bands across surface may indicate discontinuous shading normals, winding or curved geometry. Encoded colors are display diagnostics, not raw normal vectors. |
| Wireframe | Same actual triangles | Shows correspondence, abrupt transition rows, tessellation and clustering. Dense wire alone is not quality. |

Use original front/side references to judge the actual shape even if the pattern vanishes. Report material types skipped by diagnostic. Keep non-hair materials intact. Removing alpha maps can reveal normally hidden hair cards; use alpha-preserving and two-sided diagnostic passes only when you explicitly label the changed assumption. Do not treat an unlit or Lambert pass as proof of MToon compatibility.

For a locally loaded VRM with pinned Three.js and three-vrm, call the helper **serially** in the render session:
```js
import {withDiagnosticMaterials, MODES} from './scripts/runtime_material_isolation.mjs';
const select = mesh => selectedHairNames.has(mesh.name);
for (const mode of MODES) {
  await withDiagnosticMaterials(THREE, vrm.scene, select, mode, async info => {
    // Keep camera/light/pose fixed here; render and capture the canvas.
    renderer.render(scene, camera);
    await capture(mode, renderer.domElement, info); // caller-supplied function
  });
}
```
It clones the original MToon material, removes mapped color/normal/shade/other accessory textures, leaves original objects and source textures alone, and restores/disposes replacements even on an exception. It does not load the VRM, set camera, or render by itself. Actual runtime render and visual review remain your responsibility.

## Root, surface and UV source data

Measure roots from **explicit** construction anchors or a named source root vertex group; imported vertex array index/order is not general-purpose root metadata. Keep measurements in one head-local or fixed world frame. For a common 1-unit head width, a span of 0.05 is 5% of width; do not set universal thresholds. In a closed-source VRM without authoring guides, say root distribution unmeasured unless you establish correspondence.

Example manifest (schematic units only):
```json
[
  {"name":"front-lock", "root":[0.01,0.0,0.1], "next":[0.04,-0.02,0.09]},
  {"name":"rear-lock", "root":[-0.02,0.03,0.12], "next":[-0.04,0.07,0.09]}
]
```

```bash
blender -b -Y --python-exit-code 1 -P scripts/crown_diagnostics.py -- \
  --blend input.blend --hair 'Hair_*' --roots guides.json \
  --ref-span 0.18 --axes 0 1 --self-contacts --output diagnosis.json
```

Alternatively use `--root-group Name` instead of `--roots` to compute an equal-weight root centroid; no next tangent is inferred. `--ref-span` is your real measured head width, not a default model dimension; `--axes` is the projection plane in that source frame. Use a fresh output path. The report contains normalized root extent, nearest spacing, absolute radial tangent alignment (where measurable), explicit guide inputs, source topology/winding, finite coordinates, triangle area, UV singularity/seams/area ratio, dihedral and interpolated corner normal discontinuity. The optional BVH test detects nonadjacent triangle overlap candidates *within* each selected mesh, not cross-mesh or dynamic collisions. Open edges, repeated UVs, raw seams and hard normal splits may be intentional; compare against the source and inspect contact areas. A mesh with consistent winding can still look like a helmet.

For custom construction code, import and call `join_metrics(matches, span)` with independently matched cross-boundary positions `a,b` and optional directed flow tangents `a_tangent,b_tangent` to measure relative gap and turn across a planned transition. Tangents must point toward the same root-to-tip flow, not opposite outward directions. Explicit correspondences are necessary; nearest point on an unrelated overlapping strip can falsely suggest continuity.

## Failure evidence and response

These are observations from completed private development studies, not universal severity thresholds; assets, model identities, raw private measurements and third-party geometry are not part of this module.

| Failure | Reproduction condition / observed cause | Tested response / result | Further work |
|---|---|---|---|
| Radial flower/petal crown | A group of wide independent roots clustered in a small projected patch; numerous outgoing locks read as radial petals under top view. | Distributed common guide start line with connected walls changed the directional topology; rear radial petals diminished, large seams were recoverable. Merely rotating/moving one center or adding locks did not solve the architecture. | No professional visual pass: retained fringe roots remained concentrated. Design an asymmetric part and transitions for the whole affected region, not just the new rear structure. |
| Regular V / herringbone on shared part | Regular UV lanes and repeated directional contrast mirrored near a part. Shape formerly blamed alone. Controlled actual three-vrm texture-free MToon/Lambert/normal/flat renders made the prominent V almost disappear; a smooth helmet surface and old silhouette protrusions remained. | Isolation established a **material/UV-dominated** visible mark and independent geometric defects; this is a diagnostic success, not a proven artistic repair. | Compare local material changes with original textures held and separately re-sculpt the large shape. Use continuous flow UVs across joins and deliberately nonperiodic artist-designed broad values; don't disguise a shape flaw with noise. Inspect render at different camera/light angles. |
| Connected wall to separate fringe seam | Retained old root footprint meets new continuous sheet; hard change in depth, tangent/outline and shade. Uniform material did not erase old protrusions. | Tested root burial and UV phase shifts worsened fringe discontinuity; that candidate rejected. Another wall removed dark near-crown marks after clearance/winding correction. | Design a dedicated intermediate transition with matched surface normal, root-depth and tangent through the *whole* profile; test multiple views before claiming successful fusion. |
| Side/rear scale overlap or helmet | Wide overlapping leaves all terminate along similar line; reducing layering alone flattens profile into smooth cap. | Connected walls with tapered free ends corrected large dark gaps and reduced side scale layering but yielded overly uniform cap. | Build a cap as support only; artist-controlled dominant locks and unequal branching, embedded/covered entire roots. Separate lower volume and silhouette accent from main shape. Never use a hair object count target as proof. |
| UV/normal/MToon dark marks | Inconsistent adjacent face winding, geometric overlap, or discontinuous texture/shader orientation can each produce dark patches; material swap distinguishes them. | Correcting winding and actual scalp/ear clearance eliminated dark holes in the tested connected candidate; sampled body/face collisions dropped to zero. The source audit also detected same-direction shared edges and UV-singular cap-like triangles in old retained accent strips, independently of the new wall. Their removal avoided reuse of those defective strips. A generic replacement guide now maps end-cap disks as separate 2-D UV islands; two synthetic closed lofts verified zero singular UVs and winding mismatch. Texture-free tests distinguish a separate V artifact. | Audit directed shared edges and corner normal angle/UV seam; preserve intentionally duplicated seam loops; compare flips/degenerate UVs and actual material. Check real BVH in pose sequence; don't generalize a pass to all geometry. |
| Spring residuals despite zero sampled face/clothes intersections | Existing collider/joint endpoints can overlap in runtime simulation; a static triangle test measures a different quantity. A previously preserved spring configuration kept the same residual counts in a new mesh. | Pair-level accounting localized three nape joints against one neck sphere. The fitted neck capsule improved actual protected-region sample coverage while retaining the legacy sphere/group/radii; nape-only assignment and modest tuning reduced peak residual on both the original and expanded motion trajectory. See the measured example below; this is not proof of zero contacts. | Record endpoint/collider group, frame, maximum distance deficit, dynamic test motion, actual mesh-vs-body contacts, baseline vs revision and finite motion; do not merely shrink colliders to erase a diagnostic count. |

## Subsequent controlled trial evidence
Three independent source architectures were compared in the same actual MToon environment: a smoothed existing wall with coherent material, regional separate ribbons over a support cap, and cap/primary/transition hybrid. Lowering or masking roots did not automatically cure the existing front junction; the plain wall read as a helmet, and local overlays produced raised islands over a dark cap. The hybrid also had an intra-mesh BVH candidate overlap on one new temple lock, despite generally valid winding and UVs. This is a reason to measure each lock, not just the joined crown.

A different experiment increased surface resolution deliberately, applied coherent direction-field sculpting to the connected wall and used a single directional UV atlas rather than repeating paired lanes. Actual MToon top view no longer showed the strong mirrored V pattern; source audits showed no winding errors, singular UVs, or nonadjacent BVH overlap on the replacement wall. The geometry-only approach preserved selected root-underlap and lacked newly detected self-overlap in the changed/retained mesh set, but the crown remained rounded/lumpy and the front transition visibly separated. Rear ends remained too regular. This is evidence for substantially changing the direction field and UV architecture, not proof that such a cap is artistically adequate. A specific pre-existing set of lower closed strands retained singular cap UVs; separate source audits confirmed these were inherited, not fixed by the new crown. Audit both the new meshes and exact retained set before claiming zero UV or source-topology defects.

## Spring-specific follow-up: fit coverage, not the score
A later actual VRM runtime check localized small residuals to nape roots against one neck sphere. The solver first resolves penetration and then enforces fixed bone length in one pass, which can reintroduce a small residual; repeating an identical collider can alter solver order and artificially erase the statistic. Do not introduce duplicates as a performance fix.

In an anonymized development trial, the legacy neck sphere left parts of the measured neck skin outside its coverage. A geometry-fitted oriented capsule covered the sampled skin while keeping the original sphere and collider groups. Targeted nape-chain assignment and modest stiffness/drag tuning reduced peak overlap in both yaw-only and compound motion; residual contacts remained. Compare identical motions and report the collider-set denominator, preserve finite hair movement, and distinguish runtime endpoint residuals from dynamic surface contact. Full dynamic triangle contact and physical-broadcast testing were not established by this experiment.

For your own rig, use `segment_distance` / `collider_coverage` in `scripts/crown_diagnostics.py` to measure selected rest-skin samples against a sphere or finite capsule union in a common coordinate frame. Keep the source probe/trajectory and the covered anatomical region the same when comparing; record missing points, worst miss, joint residuals and actual hair displacement separately. The helper does not infer anatomical sample sets, generate new colliders, edit rig settings or perform a runtime physics simulation. Exact shape and tuning require validating against the target model, not copying settings from an example.

## Selection and repeat limits
Use independent approaches in meaningful PoCs: (A) local repair of the existing walls and broad-flow material, (B) multiple regional guides with interpolated directions, (C) under-cap plus individual primary/transition/secondary locks. Keep comparable mesh/material-only passes separate. Fail a candidate on visual regression even if its count of vertices or contacts is good. Save negative experimental findings privately with controlled reproduction before switching approaches; no release if aesthetic or technical gates fail.
