"""Build and round-trip a small storage case in a fresh factory-startup scene."""
import sys
import tempfile
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import studbridge

studbridge.register()
scene = bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
parts = []
colors = []
for name, rgb in [('Orange', (1,.16,.01)), ('Rubber', (.02,.04,.07)), ('Steel', (.34,.48,.58))]:
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    colors.append(material)


def part(position, size, color):
    bpy.ops.mesh.primitive_cube_add(location=position)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(colors[color])
    parts.append(obj)


part((0,0,0), (4,2,2), 0)
part((0,0,.49), (4.08,2.08,.12), 1)
for x in [-1.65,1.65]:
    part((x,0,0), (.28,2.14,2.14), 1)
    part((x,-1.1,.45), (.32,.12,.55), 2)
for x in [-.48,.48]:
    part((x,-1.1,.04), (.14,.3,.36), 1)
part((0,-1.27,.04), (1.1,.16,.18), 2)
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
case = bpy.context.object
case.name = 'StorageCase'
bevel = case.modifiers.new("Edges", "BEVEL")
bevel.width = .045
bevel.segments = 2
scene.sb_floor = True
scene.sb_budget = 10000
with tempfile.TemporaryDirectory() as directory:
    scene.sb_folder = directory
    bpy.ops.studbridge.run(export=True)
    folder = Path(directory)/'StudBridge'
    print((folder/'report.csv').read_text())
    case.hide_render = True
    case.hide_set(True)
    bpy.ops.import_scene.fbx(filepath=str(next(folder.glob('*.fbx'))))
    prop = bpy.context.selected_objects[0]
    assert abs(min((prop.matrix_world @ v.co).z for v in prop.data.vertices)) < .0001
    print('CASE PASS')
studbridge.unregister()
