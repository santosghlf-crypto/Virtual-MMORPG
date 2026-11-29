# Scene Factory — external art tools
All optional production-side tools; no Android dependency or subscription. The procedural generator remains offline by default.

- Poly Haven: python factory/asset_sources.py texture concrete_floor_01 — downloads cached diffuse texture at 1k and records provenance. Powered by Poly Haven; unique User-Agent, public API terms.
- Quaternius: python factory/asset_sources.py pack quaternius — free STANDARD sci-fi pack only.
- Kenney: python factory/asset_sources.py pack kenney — Modular Space Kit CC0.
- Material Maker: install its free standalone executable; python factory/asset_sources.py material example.ptex --exe /path/to/material_maker --out ./materials. Select the exported diffuse PNG for assembly. Graphs must be supplied; no fabricated graphs or bundled binary.
- Blender: python factory/assemble.py base.vscene art.json final.vscene --blender blender. Uses actual imported meshes and texture images, embeds GLB, validates scene budgets, collisions and spawn, preserves provenance in a separate credits JSON.
Example art.json:
```json
{"textures":{"floor":{"file":"materials/sand.png","source":"https://polyhaven.com/a/example","license":"CC0"}},"props":[{"file":"models/crate.glb","source":"https://kenney.nl/assets/modular-space-kit","license":"CC0","position":[4,1],"size":1.5,"yaw":90,"solid":true}]}
```
Coordinates are Godot X/Z, size in metres (largest dimension). Paths relative to art.json. Only trusted asset files should be supplied. Blender downscales images to at most 512 pixels, reduces individual meshes above 15k faces, and validates final limits. Credits must accompany any CC-BY assets including author. No external downloads during normal generation; an optional live GitHub workflow checks providers. Quaternius/Kenney download URLs may change. API availability, Material Maker exports and appearance in Android must be verified independently. This is an integration layer, not a natural language asset selector; prop placement and texture mapping are supplied by campaign art specs.
