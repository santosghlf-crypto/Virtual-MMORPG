# Virtual Tabletop — produção 2.5D (branch de reforma)

A nova fábrica de mapas pré-renderizados está em [factory/2_5d/README.md](factory/2_5d/README.md). Edite [a solicitação](factory/2_5d/requests/current.json) para acionar o workflow automático. O player experimental separado e a [integração nativa Godot/Android](docs/VMAP25D_NATIVE.md) consomem imagem, profundidade geométrica e navegação; os formatos e salvamentos 3D anteriores permanecem intactos.

---

# Virtual Tabletop 0.2 — 3D core
A prototype of Chronus Gate's airport, built from real 3D meshes: floor, three portals, walls, check-in desks, seats and crates. One original simple sprite is included, with image import for custom miniatures. Touch blank stage to orbit; two fingers pan and pinch; tap then drag a miniature; double tap to focus. Toggle orthographic/perspective. Collision is swept against rectangular furniture footprints and stage bounds. No physics simulation, custom GLB import, map builder or campaign editor yet. Selectable sprites use screen-space hit boxes; they may be selectable even behind geometry.

Uses the existing versioned JSON persistence and image import with a separate local root. The new debug package id is com.virtualmmorpg.tabletop, intentionally separate so users can install it alongside the previous 2D prototype without uninstalling or deleting data. Old 2D code is retained, not converted; the existing 2D background is not automatically a 3D model. CI executes both smoke tests and verifies the APK signature. Android performance and gesture usability require real-device testing. All geometry and bundled SVG are original procedural assets.

