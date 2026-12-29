![StudBridge — Blender to Roblox](docs/banner.jpg)

# StudBridge 0.2.0

Export selected Blender props as individual FBX files. Check the triangle budget before writing anything, place each pivot at floor level, and get a CSV inventory of the batch.

**[Download the add-on](https://raw.githubusercontent.com/IsrealJuarez/StudBridge/main/studbridge.py)** · [Source kit](https://github.com/IsrealJuarez/StudBridge/raw/main/downloads/StudBridge-0.2.0.zip) · [12-second demo](https://raw.githubusercontent.com/IsrealJuarez/StudBridge/main/docs/demo.mp4) · [Report a Studio result](https://github.com/IsrealJuarez/StudBridge/issues/new?template=studio.md)

Tested on Blender 4.3.2 for Linux. The demo shows a Blender round trip. Roblox Studio verification is still open.

## Your first export

1. Save the add-on link as **studbridge.py**. In Blender, open Preferences → Add-ons → menu → Install from Disk. Select the Python file and enable StudBridge. If you downloaded the kit, unzip it first.
2. Save your scene. Select mesh objects in Object Mode. In the viewport press **N** and open **Roblox**.
3. Click **Check meshes**. Counts include evaluated modifiers. Recheck after edits. The default 10,000 triangles is a configurable target per object.
4. Turn on **Pivot at bottom center** for props like furniture and storage boxes. Choose an output folder and click **Export FBX + CSV**.
5. Preview one FBX in Studio. Compare dimensions against a reference part before importing the rest. If a crate should span 4 studs but measures 2, double Scale and export again with the same import settings.

## What's new in 0.2.0

| Control | Behavior |
|---|---|
| Pivot at bottom center | Places the midpoint of the lowest bounding-box face at zero, overriding other origin options. |
| Stop over-budget batches | Stops before creating a folder if any selected mesh exceeds the budget. Exact matches pass. |
| CSV dimensions | Records scaled, world-aligned X, Y and Z extents in Blender coordinates before FBX unit conversion. |

With floor placement off, **Move origins to zero** uses each object's existing origin. Disable both for pieces that share a world origin. Transforms and modifiers bake into temporary copies. The exporter restores selection and writes a new numbered folder on repeat runs.

## Try the storage case

From the project directory, run these commands separately in fresh Blender processes. The example clears the factory scene, builds a case, exports to a temporary directory and imports it again. It does not save a scene.

```sh
blender -b --factory-startup --python-exit-code 1 -P example.py
blender -b --factory-startup --python-exit-code 1 -P test_blender.py
```

Expected case report on Blender 4.3.2

```csv
file,triangles,checks,scale,pivot,width_x,depth_y,height_z
001_StorageCase.fbx,972,OK,1.0,floor,4.08,2.42,2.14
```

Tests cover repeated runs, name collisions, missing UVs, mirrored transforms, modifier counts, selection restoration, budget boundaries, scale and bottom placement.

## Help test Roblox Studio

Export a 2 × 2 × 2 cube at Scale 1 with floor placement on. Import it into Studio and record the import settings, size in studs and whether the pivot lands at the bottom center. [Share your results](https://github.com/IsrealJuarez/StudBridge/issues/new?template=studio.md), including successful imports. Please use a disposable test place.

## Limits and license

Static meshes only. Join pieces first if they belong in one file. No animation, rigs, collision generation, automatic upload or texture packing. Keep textures separately. Inspect normals on mirrored objects. Warnings are advisory except empty meshes and optional budget enforcement. Failed exports can leave partial folders.

Independent community project. Code licensed under [GPL-3.0-or-later](LICENSE). Contributions welcome. Please include a minimal reproduction and run the Blender tests before submitting changes.
