import tempfile
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).parent))
import studbridge

studbridge.register()
ctx = bpy.context
scene = ctx.scene
cube = ctx.object
cube.location.x = 10
cube.name = "Box/A"
cube.scale.x = -2
cube.modifiers.new("Bevel", "BEVEL")
bpy.ops.mesh.primitive_cube_add()
other = ctx.object
other.name = "Box A"
other.data.uv_layers.remove(other.data.uv_layers.active)
other.data.update()
cube.select_set(True)
ctx.view_layer.update()
print("UV",len(other.data.uv_layers))
scene.sb_budget = 12
with tempfile.TemporaryDirectory() as temp:
    scene.sb_folder = temp
    for _ in range(2):
        assert bpy.ops.studbridge.run(export=True) == {'FINISHED'}
        assert ctx.object == other and set(ctx.selected_objects) == {cube, other}
        assert cube.location.x == 10 and cube.scale.x == -2
    assert len(list(Path(temp).glob("*/*.fbx"))) == 4
    folder = Path(temp)/"StudBridge"
    report = (folder/"report.csv").read_text()
    print(report)
    assert all(x in report for x in ("MIRRORED", "NO UV", "OVER BUDGET"))
    for path in sorted(folder.glob("*.fbx")):
        bpy.ops.import_scene.fbx(filepath=str(path))
        assert len(ctx.selected_objects) == 1
        assert ctx.selected_objects[0].location.length < 0.001
        print(ctx.selected_objects[0].name, len(ctx.selected_objects[0].data.polygons), len(ctx.selected_objects[0].data.loop_triangles))
        assert len(ctx.selected_objects[0].data.polygons) == (12 if path.name.startswith("001") else 44)
studbridge.unregister()
print("PASS")
