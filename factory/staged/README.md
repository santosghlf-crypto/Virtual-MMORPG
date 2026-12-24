# Staged scene factory — pilot C-07

This additive pipeline keeps VSCENE v1 and the active Android APK untouched. The authored JSON brief is the editable intermediate representation: room function and dimensions, explicit architectural partitions/doors, semantic furniture, local light placement, and required reachable narrative waypoints. It is not yet a natural-language AI service: an agent or human turns the brief into the JSON and reviews visual previews. No assets are downloaded and no AI API key or GPU service is required. The authored procedural artwork is a baseline, not a substitute for illustration feedback.

## Build a playable stage

Requirements: Python 3 + Pillow + DejaVu font, Blender 4.x (tested 4.3.2), Godot 4.x GL compatibility (local validation 4.8; workflow pins project Godot 4.6). From repo root:

```sh
factory/staged/run.sh factory/staged/lab.json /tmp/c07-new-build
```

The compiler rejects invalid walls, overlapping doors/furniture, inaccessible rooms, invalid lights and collision count. The Blender stage builder generates semantic prop geometry and painted surfaces, batches geometry by material to reduce draw calls, embeds textures, then exports GLB; the package stores engine-native lights/collisions separately. Actual re-imported GLB previews (top, opposite, isometric and detail) are bound to the exact model SHA-256. CPU Cycles preview is approximate, not Android lighting parity. The render uses no optional denoising build dependency. Godot imports the VSCENE into an isolated save root, opens it, verifies reachable waypoints, obstacles and indoor lights, and returns to the original built-in stage. Technical report independently checks budgets and provenance. Art direction and mobile performance remain manual approvals.

Deliver `SCP_Laboratorio_C07.vscene`, not just the PNG, and optionally the previews and report. Import as a new scene in the existing V21 app. Do not overwrite or delete existing scenes. Add it to a campaign group manually. This pilot does not replace the original SCP maps or implement automatic actor transfer, fog of war, or cinematic bookmarks. Next: obtain device feedback on this pilot and extend the blueprint/prop vocabulary, then proceed to the three planned Breach maps and engine work.
