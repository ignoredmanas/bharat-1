"""
Bharat 1 - builds the landscape material /Game/Materials/M_BharatLandscape
  - green grass with patchy light and dark areas
  - drier, yellower grass on high ground
  - dark rock on steep slopes

Run it INSIDE the Unreal Editor. Type this in the Cmd box at the bottom-left
(change the path if your repo is somewhere else):

    py D:/Dev/bharat-1/tools/unreal/create_landscape_material.py

If Unreal says it does not know "py", turn on the plugin first:
Edit > Plugins > search "Python Editor Script Plugin" > tick it > restart the editor.
"""
import unreal

MEL = unreal.MaterialEditingLibrary
PACKAGE = "/Game/Materials"
NAME = "M_BharatLandscape"
ASSET_PATH = f"{PACKAGE}/{NAME}"


def set_prop(obj, name, value):
    """Set a property, but only warn (never stop) if this Unreal version names it differently."""
    try:
        obj.set_editor_property(name, value)
    except Exception as err:
        unreal.log_warning(f"[Bharat1] could not set '{name}': {err}")


# start fresh if the material already exists
if unreal.EditorAssetLibrary.does_asset_exist(ASSET_PATH):
    unreal.EditorAssetLibrary.delete_asset(ASSET_PATH)

tools = unreal.AssetToolsHelpers.get_asset_tools()
mat = tools.create_asset(NAME, PACKAGE, unreal.Material, unreal.MaterialFactoryNew())


def node(cls, x, y):
    return MEL.create_material_expression(mat, cls, x, y)


def const(value, x, y):
    n = node(unreal.MaterialExpressionConstant, x, y)
    set_prop(n, "r", value)
    return n


def colour(r, g, b, x, y):
    n = node(unreal.MaterialExpressionConstant3Vector, x, y)
    set_prop(n, "constant", unreal.LinearColor(r, g, b, 1.0))
    return n


def link(src, dst, pin):
    MEL.connect_material_expressions(src, "", dst, pin)


def two_inputs(cls, a, b, x, y):
    n = node(cls, x, y)
    link(a, n, "A")
    link(b, n, "B")
    return n


def blend(a, b, alpha, x, y):
    n = node(unreal.MaterialExpressionLinearInterpolate, x, y)
    link(a, n, "A")
    link(b, n, "B")
    link(alpha, n, "Alpha")
    return n


def one_input(cls, src, x, y):
    n = node(cls, x, y)
    link(src, n, "")
    return n


def channel(src, which, x, y):
    n = node(unreal.MaterialExpressionComponentMask, x, y)
    for c in "rgba":
        set_prop(n, c, c == which)
    link(src, n, "")
    return n


# ---- colours (linear values, so they look darker than you might expect) ----
grass_dark = colour(0.030, 0.095, 0.015, -1500, -700)
grass_light = colour(0.075, 0.180, 0.035, -1500, -550)
dry_grass = colour(0.200, 0.155, 0.060, -1500, -400)
rock = colour(0.085, 0.078, 0.070, -1500, -250)

# ---- patchy grass: noise based on world position ----
noise = node(unreal.MaterialExpressionNoise, -1500, -80)
set_prop(noise, "scale", 0.0006)
set_prop(noise, "levels", 4)
set_prop(noise, "output_min", 0.0)
set_prop(noise, "output_max", 1.0)
patch = one_input(unreal.MaterialExpressionSaturate, noise, -1250, -80)
grass = blend(grass_dark, grass_light, patch, -1000, -550)

# ---- higher ground gets drier grass (0 at 120 m, 1 at 280 m) ----
world_pos = node(unreal.MaterialExpressionWorldPosition, -1750, 250)
height = channel(world_pos, "b", -1500, 250)
above = two_inputs(unreal.MaterialExpressionSubtract, height, const(12000.0, -1500, 380), -1250, 250)
scaled = two_inputs(unreal.MaterialExpressionMultiply, above, const(1.0 / 16000.0, -1250, 380), -1000, 250)
high = one_input(unreal.MaterialExpressionSaturate, scaled, -800, 250)
grass_final = blend(grass, dry_grass, high, -550, -350)

# ---- steep slopes become rock (starts near 30 degrees, full near 46) ----
normal = node(unreal.MaterialExpressionVertexNormalWS, -1750, 600)
flatness = channel(normal, "b", -1500, 600)
steep = two_inputs(unreal.MaterialExpressionSubtract, const(0.85, -1500, 730), flatness, -1250, 600)
sharp = two_inputs(unreal.MaterialExpressionMultiply, steep, const(6.0, -1250, 730), -1000, 600)
rock_amount = one_input(unreal.MaterialExpressionSaturate, sharp, -800, 600)
final_colour = blend(grass_final, rock, rock_amount, -300, -100)

# ---- plug into the material ----
MEL.connect_material_property(final_colour, "", unreal.MaterialProperty.MP_BASE_COLOR)
MEL.connect_material_property(const(0.92, -300, 200), "", unreal.MaterialProperty.MP_ROUGHNESS)

MEL.recompile_material(mat)
unreal.EditorAssetLibrary.save_loaded_asset(mat)
unreal.log(f"[Bharat1] Created {ASSET_PATH}. Pick it as the Landscape Material when importing.")
