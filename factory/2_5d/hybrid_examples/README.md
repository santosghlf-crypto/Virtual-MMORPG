# Hybrid artwork stage

Render the physical reference first (including geometry-derived Z and index passes).
An image model may restyle the reference, with explicit instructions to preserve
camera, layout, silhouettes and foot contacts. The art provider is intentionally
decoupled; no keys or network access are needed for deterministic packaging.

Supply the reference output folder, AI artwork PNG, and calibration JSON:
```sh
factory/2_5d/run_hybrid.sh /absolute/reference /absolute/art.png /absolute/calibration.json /absolute/finished
```
The calibration requires source and art SHA256, at least eight distributed
paired landmarks, and explicit visual review of silhouettes and walk surfaces.
Do not set review booleans if artwork adds new collision geometry or deforms the
scene appreciably. Affine fit and leave-one-out residual must pass; the threshold
is 12 reference pixels. This is a review-assisted workflow, not automated
semantic agreement. The visual AI image and physical reference are separate
inputs. Landmark errors are sample estimates, not pixel-perfect edge guarantees.

Sietch Aurum pilot: exact 17 paired visually chosen landmarks, 2.91px RMS,
7.57px max held-out residual; original geometric depth preserved. Native Godot
4.6 import and all eight routes passed; 1,010 occluded ground samples and actual
GL shader screenshot with 186 changed pixels when occlusion toggled. Package
SHA256 12b79fa2a7f60f6def3e30cdc5731b94b2d5a8ae80ae8400bda4e4d36b7e78eb,
3,874,151 bytes. Image art is approved by Gabriel; no real Android performance
claim. The source image and original reference are intentionally external
inputs to the example calibration and must match its hashes.
