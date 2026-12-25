# Map Factory 2.5D — new production architecture
The owner explicitly requested a reform toward pre-rendered, high visual fidelity, playable 2.5D with automation, rather than making every scene by hand. This experimental branch **preserves all previous Godot/GLB factory paths and APK code**. The new compiler exports a standalone web player and portable `VMAP25D` bundle; the native Godot integration on this reform branch now supports it, as documented in [VMAP25D_NATIVE](../../docs/VMAP25D_NATIVE.md). No paid services, model inference, or API keys needed.

## Start here — without the assistant
1. Edit `requests/current.json` in the reform branch (GitHub web/mobile). Choose `access`, `laboratory`, or `warehouse`, cold/warm/emergency mood, size 18–30 × 14–22 metres, sparse/standard/detailed density, seed and title. Commit. The `Map Factory 2.5D` workflow performs a deterministic generation, rendering, packaging and validation. Unsupported values fail rather than silently generate incorrect data.
2. Download the Actions artifact. Open the standalone HTML in a browser that permits local HTML scripts, or unzip the `.vmap25d` archive and serve its files locally (`python3 -m http.server 8000 --directory <folder>`). No network is required by the player itself. If the branch workflow is not available for manual dispatch before merge, edit the request file instead; the branch push trigger works independently.
3. Select a miniature and tap the floor; drag/pinch or use zoom buttons. Toggle area overlay or depth; press Testar passagem to traverse a validated route. A character cannot click a nearer wall instead of the ground. The first version uses one planar floor per map, distinct from the separate Nexus demo's two-level manually authored navigation. Additional levels/portals are next; current native Godot support is one ground level.

## Data contract / pipeline
`request.json → generate_blueprint.py → compile_blueprint.py → render_cycles.py → package_map.py → verify_map.py → player`

- Request generator: deterministic template library with controlled variations, three supported interior archetypes and an open desert-city archetype, three moods and constrained density. Arbitrary fantasy or city natural-language-to-layout generation is not yet supported. For fully bespoke maps supply a validated blueprint JSON directly.
- Blueprint: physical bounds, wall segments, modular props, real lights, camera, spawn, walkable floor rectangles and required waypoints. The compiler checks overlap, clearance, connected component, grid budget and all waypoints, then exports a compressed run-length grid.
- Cycles: original parametric PBR surfaces, indirect/area lighting, denoising, exact orthographic beauty and geometric Z/object-index passes. Camera projection and depth transform extracted from the same camera. `depth.u16` uses little-endian centimetres, row-major top-left; `ids.u16` uses object index. The render's camera, geometry and passes are not guessed from an image.
- Player: inverse camera projection, world-space grid path finding, calibrated per-pixel sprite depth against rendered Z. A depth mask occludes real wall/prop geometry exactly within quantization tolerance, without a manually authored polygon. Baked art remains untouched. No live high-cost scene render on Android.
- QA gate: hash every input/output, calibrate depth at visible floor locations, require genuine occluded ground points, check connected routes, require exact package ZIP CRCs, verify the navigation and rendering functions. Source-only 2.5D workflow runs in GitHub Actions without deploying the APK or publishing a public Site.

## Local
```bash
python factory/2_5d/generate_blueprint.py factory/2_5d/requests/current.json /tmp/blueprint.json
BLENDER_BIN=/path/to/blender-4.5.3 factory/2_5d/run.sh /tmp/blueprint.json /tmp/map25d-new
```
Official Blender 4.5.3 build is required for its CPU denoiser; the distro 4.3.2 package lacked OpenImageDenoise. Python 3 with Pillow and Node for validation. New output directories only. To inspect a manually authored arbitrary blueprint invoke `run.sh` directly.

## Validated local first build
C-07 access: 1440×1050 beauty, 3,568 reachable grid cells, 5 mandatory routes, 20 obstacle rectangles, 3,382 calibrated floor samples, 174 occluded walkable samples, max measured Z error 0.01704 m. Seven Python tests and player tests passed. Exact local `c07_access.vmap25d` SHA256 `5e5d5d752bc4cfcb0190f8de8d4395371b44146b982c149585eea86e07248224`; 2,035,062 bytes. CPU render physically based but artistic quality, native integration and phone performance remain independent review items. No FPS claim.

## Recovery
Five original branches and complete history preserved in pre-reform Git bundle (verified by restoring the bundle and checking all refs and git fsck). Backup refs on GitHub: `backup/20261224-pre-25d-main`, `backup/20261224-pre-25d-phase-2-scenes`, `backup/20261224-pre-25d-factory-qa`. Bundle SHA256 `2d7ed5d834b38b4c38c1362c9524962591e70128e26b13ac990ffafae050b8b0`. Restore with `git clone --mirror Virtual-MMORPG-antes-reforma-2_5D.bundle recovered.git`.

## Open desert city (reusable)
Choose `desert_city` in the manual GitHub workflow or run the example `requests/desert_city.json`.
It accepts 40–64 × 30–48 m, the same deterministic integer seed, density and lighting choices.
The district has an open civic avenue, cross streets, bazaar, citadel, archive and cistern, with no perimeter walls. Its original sandstone façades, shaded market stalls, roof vents and water markers are generated from world footprints, with baked Cycles depth and color. All buildings are exterior solid footprints (not browsable interiors); repeat runs need no image AI or token-consuming API.

## Cinematic AI art layer
The optional [hybrid artwork stage](hybrid_examples/README.md) accepts external artwork,
calibrates it to the physical reference, requires explicit silhouette/walk review,
rejects landmark disagreement, and preserves exact reference depth and navigation.
The native client needs no new APK and no image-generation API.
