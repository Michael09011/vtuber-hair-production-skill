# Hair Production v1.4.5 — standalone companion module
This asset-free module consolidates verified design-first VRoid donor selection and fitting, Blender geometry diagnostics, MToon styling, physics-only stabilization, regression and real-device handoff. It is separate from [VTuber Production v1.1.0](https://github.com/Michael09011/vtuber-production-skill/releases/tag/v1.1.0); the 2D/Cubism skill and public release are unchanged. The previous experimental guides remain available for legitimate local repairs, not repeated whole-head reconstruction.

## Installation
Copy the entire `vtuber-hair-production` directory into the Codex skills directory beside the existing 2D skill. `SKILL.md` is the entrypoint. The module is source/fixtures only: no private character data, commercial assets, models, textures, external add-on code, or proprietary AI model. Only this asset-free source module is distributed; third-party or private character assets remain subject to their own licenses.

## Testing
- Python 3 with numpy/Pillow: `python tests/test_alpha_safe_tint.py`, `python tests/test_spring_only_audit.py`, `python tests/test_crown_diagnostics.py`, `python tests/test_spring_tail.py`, `python tests/test_radial_profile.py`, `python tests/test_bezier_loft.py`.
- Blender 4.3.2 tested: run `blender -b -Y --python-exit-code 1 --python tests/test_synthetic.py` and the corresponding Blender-specific tests; `python tests/test_bezier_cli.py` tests source-copy/refusal/reopen. `BLENDER_BIN` can select the executable.
- Runtime tests: install the locked dependencies under `tests/runtime` via `npm ci --ignore-scripts --no-audit --no-fund`. Then `THREE_RUNTIME_MODULES="$PWD/tests/runtime/node_modules" node tests/test_material_isolation.mjs`.
- `python scripts/spring_only_audit.py BEFORE.vrm AFTER.vrm --allow-spring NAME` proves geometry, texture and unrelated JSON unchanged for selected stiffness/drag-only changes. The CLI intentionally refuses collider changes. Structural fitting requires separate evidence.
- Review `VALIDATION.md` for executed tests, versions and limitations. Historical raw reports remain on private experiment branches rather than being part of the reusable module.
