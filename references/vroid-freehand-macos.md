# VRoid Studio Freehand input (macOS verified)
Use only when actual VRoid editor operation is requested. Select a disposable model copy and an empty Freehand group; click the pencil and confirm the green guide. Do not use a Blender procedural generator to substitute for unverified VRoid interaction.

Observed on Apple Silicon macOS with VRoid Studio 2.18.1: a Retina capture was twice the window logical bounds in both dimensions. The ratio is the window backing scale, not physical screen resolution. VRoid was not foremost earlier. Exact isolated root cause remains unverified; a foreground window plus coordinate conversion and explicitly timed Quartz drag produced 6/6 strokes (2 straight, 2 curved, 2 S-shaped). All six remained after closing/reopening the file; exported VRM 1.0 had +680 hair triangles and unchanged face/body accessor data. The actual aesthetic quality is a separate gate.

- Use `scripts/quartz_input.py` with the exact disposable document title, live screenshot width/height, and individually chosen points within the visible guide. Example invocation: `python3 scripts/quartz_input.py --title 'COPY.vroid' --size W H --points '[[x0,y0],[x1,y1],...]' --duration 1.6 --activate`.
- Script checks accessibility event preflight without changing security settings. It checks foremost window, owner, coordinates, and bounds throughout. Do not grant new access or disable security. Stop if input access is unavailable.
- Mouse moved → left button down → interpolated left-dragged (~60 events/sec) during 1.5–2 seconds → up; verify visible new hair entry. For exact design never reuse unrelated screenshot coordinates.
- Save as a NEW item, save the copy; return to model selection, reopen and expand group. Export local VRM 1.0; preserve attribution and license terms, no uploading to Hub.
- Compare exported hair counts, nonhair accessor payloads and expression/humanoid mapping. No pass claim without actual UI and saved VRM.
- PyAutoGUI docs describe timed drag, but not tested here. Quartz right-drag orbit also worked with explicit deltaX/deltaY when observed in the actual VRoid viewport; angle response is not calibrated, reobserve after each rotation.
- In a separate design experiment, thinner paths around bangs and temples were created using actual UI; a separate design candidate must pass geometry, visual and physics gates before adoption.

Official refs: https://developer.apple.com/documentation/coregraphics/quartz-event-services ; https://vroid.pixiv.help/hc/en-us/articles/900005678786-How-do-I-customize-hairstyles ; https://vroid.pixiv.help/hc/en-us/articles/360012339194-Hair-Editor ; https://pyautogui.readthedocs.io/en/latest/mouse.html .
