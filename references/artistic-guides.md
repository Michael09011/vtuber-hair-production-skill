# Artist-directed 3D anime hair: independent guide lofts
Use when an existing shell or distributed procedural pattern meets topology checks but fails art direction. The author decides guide paths and shapes. The helper constructs editable geometry from *those choices*; it does not generate a professional hairstyle from a reference or guess hidden angles.

## 1. Define the design before geometry
- Compare source, reference, and previous failed candidates in front, left/right 45°, both profiles, crown and back at identical camera positions. Mark desired part, eye exposure, major silhouette lobes, sideburns, ear coverage and neckline. A hidden region not present in the art is a proposed 3D design, not measured source geometry.
- Model the broad solid volume and contour first with a **small set of individually designed major locks**. Treat a fitted cap as a root underlayer only, rather than the dominant visible exterior; a high, uniform helmet is not hair merely because directional stripes are later painted on it.
- Decide the natural path and how locks overlap across part and layering. Set guide roots/handles independently along the scalp; don't project all starts to a single radial center or distribute them by uniform polar angles. Cross-sections should differ where the reference calls for different rhythm, not because random noise was added.
- Match the same character's non-hair conventions and do not retarget body, face, rig, skinning, expression bindings or unrelated wardrobe to hide hair design errors. Keep authorized edits on a separate candidate.

## 2. Construct the three layers in order
**Primary** locks establish visible mass, asymmetric front fringe, temple/back contour, and major volume. Work in neutral material and silhouette. Do not make all profiles equally thick, wide, long, rotated or positioned on one periodic lane. 
   
**Secondary** locks bridge volume and hair-flow transitions; where an old fringe meets new crown, use a specifically authored path and matched tangents, width, thickness and root depth across the region. Match the whole profile, not merely the centerline. Prefer a few structurally meaningful transition locks to a blanket layer that conceals a join until the top rotates. Audit inter-lock penetration, scalp voids and dark holes. 
   
**Tertiary** accents are optional wisps/tips that improve selected negative spaces and contour without introducing identical plate ends or disproportionately fine noise. Add after primary/secondary neutral shape succeeds. Do not target an arbitrary mesh or triangle count.

At the part, arrange irregular intersecting *flow directions* that read as an authored part, not a chevron of mirrored UV lanes. Avoid a root-free, dark circular patch between front/back masses. Place exits near the ear and neckline at distinct positions, directions and sizes to avoid a scalloped, scaly profile.

## 3. Explicit cubic guides and editable source
The new `scripts/bezier_loft.py` helper accepts absolute cubic control positions in one coordinate frame, up/reference axis, positive width and thickness per knot, and optional twist. It samples each segment, checks adjacent tangent direction at joins (geometric direction continuity, not equality of derivative magnitudes), uses a rotation-minimizing parallel-transport frame and adds artist twist independently. It preserves a coherent cross section on curved 3D paths without reusing a fixed global up-vector at every ring. This is a reproducible construction method, not an automatic style solver. 
   
A minimal guide manifest:
```json
{
  "guides": [
    {
      "name": "ExamplePrimary",
      "layer": "primary",
      "up": [0, 0, 1],
      "profile_sections": 12,
      "steps_per_segment": 16,
      "profile_interp": "smooth",
      "section_exponent": 1.0,
      "max_join_angle_deg": 20,
      "knots": [
        {
          "co": [0.0, 0.0, 0.0],
          "handle_left": [-0.03, -0.01, 0.0],
          "handle_right": [0.03, 0.01, 0.0],
          "half_width": 0.005,
          "half_thickness": 0.002,
          "twist_deg": 0
        },
        {
          "co": [0.1, 0.07, -0.03],
          "handle_left": [0.07, 0.05, -0.01],
          "handle_right": [0.13, 0.09, -0.05],
          "half_width": 0.0005,
          "half_thickness": 0.0003,
          "twist_deg": 30
        }
      ]
    }
  ]
}
```
These numbers are a synthetic schema example, not hairstyle dimensions or a universal template. Use the target model's measured scale and coordinate system.

- Each segment is a cubic Bézier: current `co`, current `handle_right`, next `handle_left`, next `co`. Handles are absolute positions, not offsets. Every knot must include both handles. First-left and last-right are saved for editing but unused by sampled segments. Use matching incoming/outgoing handle directions at smooth joins. The default maximum join direction angle is a guard, not an aesthetic score; adjust only for deliberately shaped turns.
- `up` establishes the initial cross-section **width-axis reference**, not hair direction. If parallel to the first tangent, the helper chooses a deterministic least-aligned canonical reference. The transported frame then follows the path. `half_width` and `half_thickness` are independent radii; positive widths and thicknesses are mandatory, including tiny tip radii. This avoids a collapsed ring and zero-area cap. Make tips small enough to taper naturally but not degenerate.
- `twist_deg` is an **absolute unwrapped angle** relative to the transported frame at each knot, interpolated continuously; it is not an incremental per-ring rotation. If a transition twists from +170° through +190°, author 190°, not −170° unless the long reverse turn is intended.
- `section_exponent=1` yields an ellipse; other allowed positive values vary the superelliptic profile without changing guide placement. `profile_interp` selects smoothstep or linear interpolation of widths, thicknesses and twist. `steps_per_segment` can be an integer or list of sample counts per segment. Increase tessellation where silhouette/curvature demands it, not blindly for straight areas.
- Optional `normal_profile` lets a guide use asymmetric lenticular relief instead of a symmetrical ellipse: e.g. `{"positive_scale":1.0,"negative_scale":0.6,"positive_exponent":1.2,"negative_exponent":1.0,"positive_lateral_bias":0.12}`. The positive normal side and negative normal side independently scale/thicken and curve the profile; the bias subtly moves the positive crest across the width. Here the positive normal and negative normal directions are those of the transported, twisted frame, so choose the initial width-axis reference and inspect crown/profile before deciding which side is outward. Scales/exponents are strictly positive and bias is constrained. A heavily flattened underside may improve a lock's sculpt but can still intersect cap or adjacent locks; audit actual geometry.
- Output wall UV U follows cross-section loops with explicit seam handling; V uses cumulative centerline arclength rather than control-point index. End disks receive separate UV islands in reserved V margins (wall 0.1..0.9, caps near 0.05/0.95) to avoid singular UVs. The optional `cap_uv_atlas=false` preserves an existing V range 0..1, but disks may overlap the wall UV region.
- The output is a closed cross-section loft, with smooth wall faces and flat cap faces. Tiny cap disks, hidden root-cap seams and explicit UV seam are intentional. It is not attached to a rig and is not a proof of cross-lock clearance, UV image quality, or dynamic collision behavior.
- The helper reports a curvature/profile-width relation warning based on adjacent tangent angle and arc step. A warning is a cue to narrow the profile, soften/redistribute guide curvature or refine sampling. No warning is not a guarantee against self-intersection.
   
Create a fresh Blender review project (append-only copy if source supplied):
```bash
blender -b -Y --python-exit-code 1 -P scripts/bezier_loft.py -- \
  --guides artist-guides.json --source baseline.blend \
  --output review-candidate.blend --report guide-construction.json --editable-curves
```
If no source, omit `--source` to make a new empty review project. Inputs, output and report paths must differ; existing output and report files are refused. Mesh objects are created in primary/secondary/tertiary collections; optional hidden-render construction curve objects preserve the exact cubic handles. Avoid including these helper curves in avatar export. Editing the construction curve does **not** live-update the mesh; update the authoring JSON and explicitly regenerate the selected candidate. Input and construction report are part of versioned editable evidence.
   
For an existing procedural Blender authoring pipeline, import `loft_mesh(guide)` from the script; it uses only Python's standard library and returns deterministic `vertices`, `faces`, per-face `loop_uvs`, `samples` (center, tangent, frame, width/thickness/twist, cumulative arclength), `side_face_count`, and summary. Or import `create_mesh_object(guide,collection)` inside Blender for actual meshes; duplicate names are refused. Use sampled centerlines and rings as input for intentional hair-bone weights after shape acceptance, not as a reason to change body rig. This helper never installs a plugin, changes armature state or exports VRM.

## 4. Neutral geometry gate precedes final styling
Use a single neutral clay/Lambert/solid review material, no strand image/shade-map/MatCap, fixed camera and light. Surface normals should read distinct, intentional major shapes; top should show a coherent scalp-to-part transition; side and rear should not show stacked scales or helmet blankness. Remove dark gaps via actual profile clearance and root blending; confirm normal/winding/UV and source topology using `crown_diagnostics.py`. Cross-mesh contact and evaluated pose BVH are separate checks, as is physics.
   
If a defect is visible in neutral geometry, don't try to paint it away with repeated hair lines or increase resolution and report success. Make a different guide layout/profile, render again under the *same* conditions, and record rejected attempts in a separate branch. If the neutral result fails, stop before spending time on elaborate textures, material tuning or final export; if the user requests an experimental export, label it accurately.

After neutral shape succeeds, compare real MToon using meaningful broad painterly light/dark zones and artist-controlled highlight(s) aligned to the preserved guides. Uniform hue, directional texture with individually controlled phase, and intentionally shaped material bands should reinforce the form. Avoid mirrored repetitive stripe bands creating an apparent chevron or glossy plastic. Run original MToon vs texture-free MToon, normal display, flat and wireframe isolation from [diagnosis](diagnosis.md) on the same runtime camera, then confirm actual glTF/VRM export, import, preserved non-hair data, actual expression binding, spring coverage and visual motion. A Blender neutral material is evidence of sculpture only, not MToon fidelity.

## Observed authoring-stage lesson
In an actual private clay review, individually authored closed lofts produced a distinct silhouette rather than the prior uniform helmet, but the primary-only result had obvious crown-root openings, leaf-like overlaps and overly even back ends. Adding individually authored secondary guides improved lower/rear coverage, yet the front/crown junction and exposed root lanes persisted in the initial secondary stage. This is why the layer order is a **visual checkpoint**, not a guarantee that secondary additions fix primary design. Fix the particular root transition or underlying guide profile rather than hiding it under repeated tertiary accents; if a trial fails the neutral gate, retain it as a failed experiment and do not imply a completed commercial-style avatar.
   
The v1.3 generic helper was validated on its own synthetic geometry fixtures and separately dry-converted a real private authored guide manifest without modifying that model. The actual model production builder used its own sculpted lenticular section and local orientation logic, so the dry conversion is schema/geometry compatibility evidence only. It does not mean this reusable helper generated, rigged, textured or validated that final private character.

## Later neutral-to-runtime refinement: what not to repeat
Subsequent actual per-lock authored lofts retained broad plate-like roots and visible gaps. Fitting local roots to a scalp BVH improved proximity but did not resolve visible overlaps between different wide profiles. A separate trial kept existing front distal rings to preserve a proven silhouette and re-authored only upper roots; aggressive reflow produced a conspicuous transition seam. A more selective blend of source rings with new roots and a small set of long, explicit rear parent guides plus subordinate lower locks improved continuity without treating every visible lock identically. Broad bridge strips protruded and were rejected. Sparse tertiary accents and coherent directional UV material made a more cohesive runtime candidate, and removing two offending self-contact/crossing locks eliminated those local problems. Nonetheless plate-like upper-root boundaries and uneven rear gaps remained aesthetically unacceptable. Do not treat mesh/UV success or fewer local contacts as a neutral-art gate pass; preserve the better source shape and revise the particular overlapping principal profiles and junctions. These are observed results from a separate model-specific builder, not a claim that the generic v1.3 helper created or validated that model. Future model application requires actual per-lock, cross-lock, neutral-view and runtime checks.
