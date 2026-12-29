# StudBridge

Batch-export static Blender props for Roblox Studio. Each selected mesh gets its own triangulated FBX. A CSV records triangle counts and flags problems before you import.

## Quick start

1. Download **studbridge.py** from this repository. In Blender 4.3, open Preferences → Add-ons → menu → Install from Disk. Select the Python file and enable StudBridge.
2. Save your scene. In Object Mode select a few meshes, press **N** in the viewport and open **Roblox**.
3. Click **Check meshes**. The default 10,000 triangle budget is an adjustable project target. Missing UVs, mirrored transforms, tiny or degenerate faces and high counts are warnings. Empty meshes stop export.
4. Pick a folder and click **Export FBX + CSV**. Each run uses a fresh StudBridge folder beside earlier runs. Unsaved scenes require an absolute folder.
5. Use Studio's 3D importer to preview one FBX. Compare its size with a known part before exporting a full set. If a crate should span 4 studs but measures 2, double Scale and export again with the same importer settings.

## Example workflow

Select a toolbox, chair and lamp. Leave **Move origins to zero** enabled to export each at its own pivot. Disable it to bake world offsets into vertices for pieces sharing a common origin. Rotation, scale and evaluated mesh modifiers are baked on temporary copies. Original objects stay editable.

## Limits

One mesh per file. Join multi-piece props yourself if appropriate. No rig, animation, collision generation, texture packing or automatic upload. Keep texture files available separately. Inspect normals on mirrored assets. Failed exports may leave partial folders. Tested with Blender 4.3.2 on Linux. Roblox Studio validation pending.

## Test and contribute

Run from this directory in a fresh Blender process:

    blender -b --factory-startup --python-exit-code 1 -P test_blender.py

The test exports two batches and reimports both props from the first. For bug reports include Blender version, OS, reproduction steps and a minimal non-sensitive example. Contributions welcome under GPL-3.0-or-later. Independent community project.
