# SPDX-License-Identifier: GPL-3.0-or-later
"""StudBridge standalone Blender add-on for static props."""
import csv
import re
from pathlib import Path
import bpy
from bpy.props import StringProperty, IntProperty, FloatProperty, BoolProperty
from mathutils import Matrix, Vector

bl_info = dict(name="StudBridge", author="IsrealJuarez", version=(0, 2, 0),
               blender=(4, 3, 0), location="3D View > Sidebar > Roblox",
               category="Import-Export")


def inspect_mesh(obj, graph, budget):
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        triangles = mesh.loop_triangles
        flags = []
        if not triangles:
            flags.append("EMPTY")
        if len(triangles) > budget:
            flags.append("OVER BUDGET")
        if len(mesh.uv_layers) == 0:
            flags.append("NO UV")
        if any(t.area < 1e-12 for t in triangles):
            flags.append("DEGENERATE")
        if evaluated.matrix_world.to_3x3().determinant() < 0:
            flags.append("MIRRORED")
        return len(triangles), " | ".join(flags) or "OK"
    finally:
        evaluated.to_mesh_clear()


def write_prop(ctx, obj, graph, path, settings):
    evaluated = obj.evaluated_get(graph)
    mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
    temp = None
    try:
        matrix = evaluated.matrix_world.copy()
        if settings.sb_center or settings.sb_floor:
            matrix.translation = Vector((0, 0, 0))
        mesh.transform(Matrix.Scale(settings.sb_scale, 4) @ matrix)
        low = Vector(tuple(min(v.co[i] for v in mesh.vertices) for i in range(3)))
        high = Vector(tuple(max(v.co[i] for v in mesh.vertices) for i in range(3)))
        if settings.sb_floor:
            center = (low + high) * 0.5
            mesh.transform(Matrix.Translation((-center.x, -center.y, -low.z)))
        if matrix.to_3x3().determinant() < 0:
            mesh.flip_normals()
        mesh.update()
        temp = bpy.data.objects.new(path.stem, mesh)
        ctx.scene.collection.objects.link(temp)
        for slot, source in zip(temp.material_slots, obj.material_slots):
            slot.material = source.material
        temp.select_set(True)
        ctx.view_layer.objects.active = temp
        ctx.view_layer.update()
        result = bpy.ops.export_scene.fbx(
            filepath=str(path), use_selection=True, object_types={'MESH'},
            axis_forward='-Z', axis_up='Y', use_triangles=True,
            apply_unit_scale=False, bake_anim=False, path_mode='AUTO')
        if 'FINISHED' not in result:
            raise RuntimeError("Export cancelled for " + obj.name)
        return [round(d, 6) for d in high - low]
    finally:
        if temp:
            bpy.data.objects.remove(temp, do_unlink=True)
        bpy.data.meshes.remove(mesh)


class SB_OT_run(bpy.types.Operator):
    bl_idname = "studbridge.run"
    bl_label = "Check selected props"
    export: BoolProperty(default=False)

    @classmethod
    def poll(cls, ctx):
        return ctx.mode == 'OBJECT' and any(o.type == 'MESH' for o in ctx.selected_objects)

    def execute(self, ctx):
        scene = ctx.scene
        selected = list(ctx.selected_objects)
        active = ctx.view_layer.objects.active
        objects = sorted((o for o in selected if o.type == 'MESH'), key=lambda o: o.name)
        graph = ctx.evaluated_depsgraph_get()
        try:
            rows = [(o, *inspect_mesh(o, graph, scene.sb_budget)) for o in objects]
            scene.sb_status = '\n'.join(f"{o.name}: {n:,} tris / {flags}" for o,n,flags in rows)
            if not self.export:
                return {'FINISHED'}
            if not scene.sb_folder or (scene.sb_folder.startswith("//") and not bpy.data.filepath):
                raise ValueError("Choose an absolute folder or save your blend file first")
            if any(n == 0 for _,n,_ in rows):
                raise ValueError("Deselect empty meshes before exporting")
            if scene.sb_strict and any(n > scene.sb_budget for _, n, _ in rows):
                raise ValueError("Batch stopped. Reduce triangles or raise the budget.")
            root = Path(bpy.path.abspath(scene.sb_folder))
            root.mkdir(parents=True, exist_ok=True)
            folder = root / "StudBridge"
            for i in range(1, 100000):
                if not folder.exists():
                    break
                folder = root / f"StudBridge_{i:03d}"
            folder.mkdir()
            for obj in selected:
                obj.select_set(False)
            with (folder / "report.csv").open("w", newline="", encoding="utf-8") as stream:
                report = csv.writer(stream)
                report.writerow(["file", "triangles", "checks", "scale", "pivot", "width_x", "depth_y", "height_z"])
                for i, (obj, count, flags) in enumerate(rows, 1):
                    slug = re.sub(r'[^a-zA-Z0-9_-]+', '_', obj.name)[:70]
                    path = folder / f"{i:03d}_{slug}.fbx"
                    dims = write_prop(ctx, obj, graph, path, scene)
                    pivot = "floor" if scene.sb_floor else ("origin" if scene.sb_center else "world")
                    report.writerow([path.name, count, flags, scene.sb_scale, pivot, *dims])
            self.report({'INFO'}, f"Exported {len(rows)} props to {folder}")
            return {'FINISHED'}
        except Exception as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        finally:
            for obj in selected:
                obj.select_set(True)
            ctx.view_layer.objects.active = active


class SB_PT_panel(bpy.types.Panel):
    bl_label = "StudBridge"
    bl_idname = "SB_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Roblox'

    def draw(self, ctx):
        ui, scene = self.layout, ctx.scene
        ui.label(text="Static props • Object Mode")
        ui.prop(scene, "sb_budget")
        ui.operator("studbridge.run", text="Check meshes", icon='VIEWZOOM')
        if scene.sb_status:
            box = ui.box()
            box.label(text="Last check")
            for line in scene.sb_status.splitlines():
                name, _, info = line.rpartition(": ")
                box.label(text=name, icon='MESH_DATA')
                for part in info.split(" | "):
                    box.label(text=part)
        ui.prop(scene, "sb_folder")
        ui.prop(scene, "sb_scale")
        ui.prop(scene, "sb_floor")
        if not scene.sb_floor:
            ui.prop(scene, "sb_center")
        ui.prop(scene, "sb_strict")
        ui.operator("studbridge.run", text="Export FBX + CSV", icon='EXPORT').export = True


def register():
    for cls in (SB_OT_run, SB_PT_panel):
        bpy.utils.register_class(cls)
    S = bpy.types.Scene
    S.sb_floor = BoolProperty(name="Pivot at bottom center", default=False,
                             description="Put the bottom center of the world-aligned bounds at zero")
    S.sb_strict = BoolProperty(name="Stop over-budget batches", default=False)
    S.sb_folder = StringProperty(name="Folder", subtype='DIR_PATH', default="//exports/")
    S.sb_scale = FloatProperty(name="Scale", default=1, min=0.001, max=1000)
    S.sb_center = BoolProperty(name="Move origins to zero", default=True)
    S.sb_budget = IntProperty(name="Triangle budget", default=10000, min=1)
    S.sb_status = StringProperty(options={'SKIP_SAVE'})


def unregister():
    for key in ("sb_floor", "sb_strict", "sb_folder", "sb_scale", "sb_center", "sb_budget", "sb_status"):
        delattr(bpy.types.Scene, key)
    for cls in (SB_PT_panel, SB_OT_run):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
