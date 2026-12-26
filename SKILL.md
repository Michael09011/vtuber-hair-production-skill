---
name: vtuber-hair-production
description: Select, create, transfer, refine, and stabilize stylized hair on existing Blender/VRM humanoids while preserving the character's rig, design, UV, materials, and expression controls. Use for VRoid donor adaptation, crown/parting and clump repairs, MToon review, or design-frozen broadcast physics verification; not full-body recreation or Live2D authoring.
metadata:
  version: "1.4.5"
---
# VTuber Hair Production — v1.4.5
Standalone companion to the existing VTuber Production v1.1.0 2D/Live2D workflow. Do not replace the 2D module, assume permission to redistribute assets, or claim cross-device compatibility without testing.

## Choose the workflow by goal
- **Design-first donor selection:** [design-first donor](references/design-first-donor.md) and [source-preserving fit](references/source-preserving-fit.md). Inspect credible full donor renders and license before costly fitting. Prefer a convincing existing donor over repeating failed whole-head procedural generation. If the user selects a native sample, preserve its silhouette, UV, alpha, normal and material roles; perform local clearance correction only where it improves the render.
- **Design approved / broadcast stabilization:** [broadcast stability](references/broadcast-stability.md). Freeze full binary and nonphysics JSON, hold geometry, color, silhouette and nonhair springs unchanged. Measure actual runtime skinned surface contacts rather than relying solely on static overlaps. Try bounded hair-only stiffness/drag; distinguish weighted vs unweighted spring contacts; retain existing colliders if adding one changes neutral appearance without benefit. Use `scripts/spring_only_audit.py` (requires explicit allowed spring names). Provide user-operated real-device/OBS checklist when hardware is unavailable.
- **Native VRoid edit:** [preset transfer](references/vroid-preset-transfer.md), [Blender hybrid refinement](references/blender-hybrid-refinement.md) and, for explicitly authorized macOS Freehand input, [VRoid Freehand](references/vroid-freehand-macos.md). Verify actual editor export and final reimport; never label an automated script as manual GUI sculpt. The Quartz helper needs pre-existing permission and an authorized target window.
- **Hair geometry repair/reconstruction only when necessary:** [cause-first diagnosis](references/diagnosis.md), [hair workflow](references/workflow.md), [artist-directed guides](references/artistic-guides.md), and [hybrid inner cover](references/hybrid-inner-base.md). Compare geometry vs material (actual, neutral, normal, wire), then choose small local correction or individually authored curves with variable profile, twist, taper and directional UV. Reject repeated plate/helmet/scale seams, root gaps and eye obscuration. Do not optimize mesh count as a visual goal. Any addon must be compatible and actually executed before claiming use.
- **Third-party donor:** [external donor/license gates](references/external-donor-fit.md). Determine modification, commercial streaming and model redistribution separately. Do not upload restricted third-party textures or source files, bypass login, or assume an unspecified AI clause grants training rights.

## Common evidence gates
1. Confirm exact baseline and asset rights; work on a copy, preserve source hashes, and define the user-approved freeze set. Generated reference images are not measured geometry.
2. Render front, profiles, quarters, rear and crown under identical lighting and camera. Use real VRM 1.0 MToon. If the user has approved the design, do not re-score against earlier concept art or unnecessarily redesign.
3. Maintain face/body/clothing, skinning, humanoid and expressions; apply local hair changes only. Use `scripts/frozen_audit.py` on named objects and compare raw GLB data when appropriate. `scripts/alpha_safe_tint.py` is a non-destructive optional RGB-only operation on licensed texture copies.
4. Run [verification](references/verification.md): actual VRM load/export/reimport, expressions, five vowel/lipsync shapes, gaze, pose and dynamic spring sampling, MToon visual review. Distinguish static BVH candidates, actual skinned surface intersections, runtime collider residuals, invisible/unweighted contacts and visible defects. Do not manipulate colliders merely to pass a numeric target.
5. Record actual environment, versions, evidence and remaining limitations; separate synthetic checks from user-confirmed camera/mic/broadcast tests. Respect source rights, keep assets private, and preserve previous checkpoints. No paid services or public release without authorization.

## Validation
See [INTEGRATION.md](INTEGRATION.md) for entrypoints and the reproducible synthetic test suite. Results on one private avatar are evidence of this workflow, not universal commercial-quality certification.
