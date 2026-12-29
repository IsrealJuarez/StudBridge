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
    bpy.ops.object.select_all(action='DESELECT')
    cube.select_set(True)
    ctx.view_layer.objects.active = cube
    scene.sb_strict = True
    try:
        result = bpy.ops.studbridge.run(export=True)
        assert result == {'CANCELLED'}
    except RuntimeError as exc:
        assert "Batch stopped" in str(exc)
    assert len(list(Path(temp).iterdir())) == 2
    scene.sb_budget = 44
    scene.sb_floor = True
    scene.sb_scale = 2
    assert bpy.ops.studbridge.run(export=True) == {'FINISHED'}
    last = Path(temp)/"StudBridge_002"
    assert "floor,8.0,4.0,4.0" in (last/"report.csv").read_text()
    bpy.ops.import_scene.fbx(filepath=str(next(last.glob("*.fbx"))))
    obj = ctx.selected_objects[0]
    positions = [obj.matrix_world @ v.co for v in obj.data.vertices]
    assert abs(min(p.z for p in positions)) < 0.0001
    assert abs(max(p.z for p in positions) - 4) < 0.0001
studbridge.unregister()
print("PASS")
