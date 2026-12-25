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

## Automatic registration proposal

Install SciPy alongside Pillow and NumPy. Instead of marking points manually:
```sh
python3 factory/2_5d/auto_calibrate.py /absolute/reference/beauty.png /absolute/art.png /absolute/proposal.json --overlay /absolute/review.png
```
The CPU matcher searches for distinctive local gradient structures across the
map, rejects ambiguous matches, checks affine consensus against held-out tiles,
checks spatial coverage and refuses excess crop. No AI calls. Open the overlay
and compare **all** obstacle silhouettes and traversable surfaces before
marking the two review flags true in the proposal. Then pass the reviewed JSON
to the existing run_hybrid.sh command. Never auto-approve the flags: a good
global fit cannot prove that an AI has not invented a local obstacle or hole.

On the original Sietch Aurum GPT art/reference, the automatic proposal found
33/35 consistent matches, 16/17 held-out tiles, 2.35 px RMS and 5.01 px maximum
leave-one-out residual. Compared against the 17 independent manually placed
landmarks: 4.09 px RMS, 6.22 px max. The outline overlay was reviewed and the
full native-format package and web-player tests passed (8 routes, 25 obstacles,
5,723 calibrated floor and 1,010 occluded points); inference not needed. Fixture
tests reject unrelated/blank/rotated art and unreviewed packaging. The pilot
is evidence for this image pair only; every new map still needs semantic review.
