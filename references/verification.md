# Verification
Run on source and output in separate background Blender sessions with automatic scripts disabled. Export and re-open actual VRM using a vetted VRM Add-on. 
```bash
blender -b -Y --python-exit-code 1 -P scripts/frozen_audit.py -- --before /path/input.blend --after /path/output.blend --frozen Face Body --output audit.json
```
Set the frozen object names explicitly. When hair-only scalp material is a slot on a frozen mesh, pass that exact material name as --hair-material (allow material change only, not its mesh/UV data). The audit checks object geometry, keys, weights, UV, materials and packed image bytes, transforms, armature rest bones and actions. Inspect the result before treating a false check as failure; any intended exception must be specific and independently justified.
- Compare baseline and candidate with fixed orthographic camera and lighting in both Blender and actual three-vrm. Use same expression/control, and provide raw output plus multi-angle overview. If cap seams recur, rollback.
- Run six sampled poses (neutral, yaw +/−25°, tilt +/−18°, nod 20°) in local scene axes and inspect BVH triangle pairs for hair versus face and clothing; exclude specific scalp/skin indices only if verified from material listings. These are sampled surface intersections, not proof of continuous dynamics.
- Confirm VRM humanoid, expression binds by named mesh, morph target hashes, lookAt, metadata, colliders and springs. Confirm each actual expression and gaze in three-vrm, and motion of skinned hair relative to head over a known 60 Hz simulation sequence. Record collider endpoint overlaps separately from mesh intersections.
- Verify UV and normals finite, zero-area faces; open boundaries in hair cards can be valid. Count hair meshes and vertices, file sizes, report render device and real-time FPS separately; no false claims about broadcast devices.
- Deliver source, real render, candidate comparison, failed experiments, checksum and limitations in a separate private version. For motion, identify camera orbit versus synthetic expression/pose simulation versus live hardware.


For the cause-first diagnosis workflow, use [material isolation and source metrics](diagnosis.md).
For runtime spring residual localization, collect fixed-step per-joint/collider records in a common coordinate frame: `{joint, collider, frame, distance, radius}`. The pure Python `spring_distances` in `scripts/crown_diagnostics.py` groups checks, endpoint inside counts, worst signed penetration depth `radius-distance`, and affected frames. The caller must calculate the correct radius (including joint hit radius when appropriate) and distance to the finite collider segment for capsule handling before supplying the record. For rest-skin coverage, use `segment_distance` or `collider_coverage` with explicit common-frame surface points and spherical/capsule endpoints/radii. It cannot detect triangle contact or simulate physics. Preserve original settings, pose trajectory, frame count and time step; compare per-pair residuals and dynamic hair displacement while checking face/body contact separately. Removing a collider, shrinking coverage, or setting motion to zero to achieve fewer residuals is not evidence of improved hair behavior. Record which joints/colliders changed and any uncovered area; test head local motion versus rigid follows, no NaNs, and visual bounce before candidate acceptance.

Synthetic regression suite (no private model assets):
```bash
python tests/test_crown_diagnostics.py
blender -b -Y --python-exit-code 1 -P tests/test_crown_blender.py
blender -b -Y --python-exit-code 1 -P tests/test_guide_uv.py
blender -b -Y --python-exit-code 1 -P tests/test_synthetic.py
THREE_RUNTIME_MODULES=/absolute/path/to/pinned/node_modules node tests/test_material_isolation.mjs
```
The JS test imports the actual installed MToonMaterial class, checks all six modes, preserves original texture, and verifies cleanup even on failure; it is not a render itself. An actual three-vrm render is required for an avatar.


### v1.3 artist-authored guide regression fixtures
Run from the module directory:
```bash
python tests/test_bezier_loft.py
blender -b -Y --python-exit-code 1 -P tests/test_bezier_blender.py
python tests/test_bezier_cli.py
```
Set `BLENDER_BIN` if Blender is not on PATH. The pure tests check explicit control knots, positive variable profile, tangent direction joins, transported frame, authored twist, closed orientation, cap and arclength UVs, invalid-guide guards and deterministic non-mutation. The Blender tests create purely synthetic independent primary/secondary/tertiary curved locks, check topology/winding/finite UV/within-mesh BVH, preserve unrelated geometry and editable handles; the CLI tests append to an untouched input copy, re-open it, verify report/collections and refuse output overwrite. These fixture tests validate the construction utility, not a real character's design, retargeted physics, MToon or broadcast behavior. Continue with neutral geometry and actual runtime passes in [artistic guides](artistic-guides.md) and [diagnosis](diagnosis.md).
