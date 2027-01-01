# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Crismon Studio
"""Ink & Wash NPR: procedural ink-wash and mineral shanshui shaders for Blender 4.2+."""

import bpy


GROUP_FIVE_TONE = "Five-Tone Ink Wash"
GROUP_SHANSHUI = "Blue-Green Shanshui"
MATERIAL_FIVE_TONE = "Ink & Wash — Five-Tone Ink Wash"
MATERIAL_SHANSHUI = "Ink & Wash — Blue-Green Shanshui"

OCHRE = (0.56, 0.33, 0.13, 1.0)
MALACHITE = (0.15, 0.47, 0.31, 1.0)
AZURITE = (0.11, 0.27, 0.54, 1.0)

DEFAULT_INK = (0.045, 0.042, 0.040, 1.0)
DEFAULT_PAPER = (0.94, 0.91, 0.84, 1.0)
DEFAULT_LIGHT = (0.35, -0.55, 0.76)


def _node(nodes, bl_idname, location, label=None):
    node = nodes.new(bl_idname)
    node.location = location
    if label:
        node.label = label
    return node


def _socket(sockets, key):
    if isinstance(key, int):
        return sockets[key]
    enabled = [sock for sock in sockets if sock.name == key and getattr(sock, "enabled", True)]
    if enabled:
        return enabled[0]
    return sockets[key]


def _link(links, from_node, from_key, to_node, to_key):
    links.new(_socket(from_node.outputs, from_key), _socket(to_node.inputs, to_key))


def _set_defaults(node, values):
    for key, value in values.items():
        _socket(node.inputs, key).default_value = value


def _new_socket(group, name, in_out, socket_type, default=None, min_value=None, max_value=None, subtype=None, description=""):
    sock = group.interface.new_socket(name=name, in_out=in_out, socket_type=socket_type)
    if description:
        sock.description = description
    if subtype is not None and hasattr(sock, "subtype"):
        sock.subtype = subtype
    if default is not None and hasattr(sock, "default_value"):
        sock.default_value = default
    if min_value is not None and hasattr(sock, "min_value"):
        sock.min_value = min_value
    if max_value is not None and hasattr(sock, "max_value"):
        sock.max_value = max_value
    return sock


def _build_shared_interface(group):
    group.interface.clear()
    _new_socket(
        group,
        "Ink / Primary Color",
        "INPUT",
        "NodeSocketColor",
        default=DEFAULT_INK,
        description="Base ink or mineral pigment hue",
    )
    _new_socket(
        group,
        "Paper / Highlight Color",
        "INPUT",
        "NodeSocketColor",
        default=DEFAULT_PAPER,
        description="Xuan paper highlight and negative-space tone",
    )
    _new_socket(
        group,
        "Brush Scale",
        "INPUT",
        "NodeSocketFloat",
        default=5.0,
        min_value=0.1,
        max_value=64.0,
        description="Procedural stroke or grain frequency",
    )
    _new_socket(
        group,
        "Edge Outline",
        "INPUT",
        "NodeSocketFloat",
        default=0.42,
        min_value=0.0,
        max_value=1.0,
        subtype="FACTOR",
        description="View-angle ink contour weight",
    )
    _new_socket(
        group,
        "Wash Bleed",
        "INPUT",
        "NodeSocketFloat",
        default=0.35,
        min_value=0.0,
        max_value=1.0,
        subtype="FACTOR",
        description="Multi-octave noise distortion along tone boundaries",
    )
    _new_socket(
        group,
        "Surface Grain",
        "INPUT",
        "NodeSocketFloat",
        default=0.22,
        min_value=0.0,
        max_value=1.0,
        subtype="FACTOR",
        description="Procedural bump tactility",
    )
    _new_socket(
        group,
        "Seed",
        "INPUT",
        "NodeSocketFloat",
        default=0.0,
        min_value=-1000.0,
        max_value=1000.0,
        description="Deterministic 4D noise offset",
    )
    _new_socket(
        group,
        "Light Direction",
        "INPUT",
        "NodeSocketVector",
        default=DEFAULT_LIGHT,
        subtype="DIRECTION",
        description="Direction used for the stylized light and shadow split",
    )
    _new_socket(group, "Shader", "OUTPUT", "NodeSocketShader")


def _prepare_group(name):
    group = bpy.data.node_groups.get(name)
    if group is None:
        group = bpy.data.node_groups.new(name, "ShaderNodeTree")
    group.nodes.clear()
    _build_shared_interface(group)
    return group


def _math(nodes, operation, location, label=None, value1=None, value2=None, value3=None):
    node = _node(nodes, "ShaderNodeMath", location, label)
    node.operation = operation
    if value1 is not None:
        node.inputs[0].default_value = value1
    if value2 is not None:
        node.inputs[1].default_value = value2
    if value3 is not None and len(node.inputs) > 2:
        node.inputs[2].default_value = value3
    return node


def _vector_math(nodes, operation, location, label=None):
    node = _node(nodes, "ShaderNodeVectorMath", location, label)
    node.operation = operation
    return node


def _mix_color(nodes, location, label=None, factor=0.5):
    node = _node(nodes, "ShaderNodeMix", location, label)
    node.data_type = "RGBA"
    node.blend_type = "MIX"
    node.clamp_factor = True
    _socket(node.inputs, "Factor").default_value = factor
    return node


def _mix_shader_inputs(mix_node):
    return (
        next(sock for sock in mix_node.inputs if sock.identifier == "Factor_Float"),
        next(sock for sock in mix_node.inputs if sock.identifier == "A_Color"),
        next(sock for sock in mix_node.inputs if sock.identifier == "B_Color"),
        next(sock for sock in mix_node.outputs if sock.identifier == "Result_Color"),
    )


def _link_mix(links, mix_node, factor_from, a_from, b_from):
    factor_sock, a_sock, b_sock, result_sock = _mix_shader_inputs(mix_node)
    if factor_from is not None:
        links.new(factor_from, factor_sock)
    if a_from is not None:
        links.new(a_from, a_sock)
    if b_from is not None:
        links.new(b_from, b_sock)
    return result_sock


def _noise_4d(nodes, location, label, scale, detail, roughness, distortion=0.0):
    node = _node(nodes, "ShaderNodeTexNoise", location, label)
    node.noise_dimensions = "4D"
    node.noise_type = "FBM"
    _set_defaults(
        node,
        {
            "Scale": scale,
            "Detail": detail,
            "Roughness": roughness,
            "Lacunarity": 2.0,
            "Distortion": distortion,
        },
    )
    return node


def _shared_coords_and_light(nodes, links, group_input):
    geometry = _node(nodes, "ShaderNodeNewGeometry", (-1480, 220), "Geometry")
    light_norm = _vector_math(nodes, "NORMALIZE", (-1260, -40), "Light Normalize")
    ndotl = _vector_math(nodes, "DOT_PRODUCT", (-1040, 80), "N Dot L")
    lambert = _math(nodes, "MAXIMUM", (-820, 80), "Clamped Lambert", value2=0.0)
    lambert.use_clamp = True

    _link(links, group_input, "Light Direction", light_norm, 0)
    _link(links, geometry, "Normal", ndotl, 0)
    links.new(light_norm.outputs["Vector"], ndotl.inputs[1])
    links.new(ndotl.outputs["Value"], lambert.inputs[0])
    return geometry, lambert


def _shared_bleed_and_brush(nodes, links, group_input, geometry):
    wash_noise = _noise_4d(nodes, (-1480, -280), "Wash Noise", 2.4, 6.0, 0.55, 0.35)
    wash_fine = _noise_4d(nodes, (-1480, -560), "Wash Fine", 7.5, 4.0, 0.48, 0.15)
    brush_wave = _node(nodes, "ShaderNodeTexWave", (-1480, -840), "Brush Wave")
    brush_wave.wave_type = "BANDS"
    brush_wave.bands_direction = "Y"
    brush_wave.wave_profile = "SIN"
    _set_defaults(brush_wave, {"Distortion": 2.4, "Detail": 3.0, "Detail Scale": 1.4, "Detail Roughness": 0.55})

    brush_scale = _math(nodes, "MULTIPLY", (-1700, -700), "Brush Frequency", value2=1.0)
    wash_scale = _math(nodes, "MULTIPLY", (-1700, -420), "Wash Frequency", value2=0.55)
    fine_scale = _math(nodes, "MULTIPLY", (-1700, -560), "Fine Frequency", value2=1.35)

    bleed_center = _math(nodes, "SUBTRACT", (-1040, -280), "Bleed Center", value2=0.5)
    bleed_fine = _math(nodes, "SUBTRACT", (-1040, -500), "Fine Center", value2=0.5)
    bleed_mix = _math(nodes, "MULTIPLY_ADD", (-820, -360), "Bleed Combine", value2=0.65)
    bleed_amt = _math(nodes, "MULTIPLY", (-600, -360), "Bleed Amount")
    brush_center = _math(nodes, "SUBTRACT", (-1040, -840), "Brush Center", value2=0.5)
    brush_amt = _math(nodes, "MULTIPLY", (-820, -840), "Brush Amount", value2=0.12)

    _link(links, geometry, "Position", wash_noise, "Vector")
    _link(links, geometry, "Position", wash_fine, "Vector")
    _link(links, geometry, "Position", brush_wave, "Vector")
    _link(links, group_input, "Seed", wash_noise, "W")
    _link(links, group_input, "Seed", wash_fine, "W")
    _link(links, group_input, "Brush Scale", brush_scale, 0)
    _link(links, group_input, "Brush Scale", wash_scale, 0)
    _link(links, group_input, "Brush Scale", fine_scale, 0)
    links.new(wash_scale.outputs["Value"], wash_noise.inputs["Scale"])
    links.new(fine_scale.outputs["Value"], wash_fine.inputs["Scale"])
    links.new(brush_scale.outputs["Value"], brush_wave.inputs["Scale"])
    _link(links, wash_noise, "Factor", bleed_center, 0)
    _link(links, wash_fine, "Factor", bleed_fine, 0)
    links.new(bleed_center.outputs["Value"], bleed_mix.inputs[0])
    links.new(bleed_fine.outputs["Value"], bleed_mix.inputs[2])
    links.new(bleed_mix.outputs["Value"], bleed_amt.inputs[0])
    _link(links, group_input, "Wash Bleed", bleed_amt, 1)
    _link(links, brush_wave, "Factor", brush_center, 0)
    links.new(brush_center.outputs["Value"], brush_amt.inputs[0])
    return bleed_amt, brush_amt


def _shared_outline_and_grain(nodes, links, group_input, geometry):
    layer = _node(nodes, "ShaderNodeLayerWeight", (-1480, 520), "Contour Facing")
    _set_defaults(layer, {"Blend": 0.35})
    outline_inv = _math(nodes, "SUBTRACT", (-1260, 520), "Invert Facing", value1=1.0)
    outline_pow = _math(nodes, "POWER", (-1040, 520), "Outline Curve", value2=1.6)
    outline_w = _math(nodes, "MULTIPLY", (-820, 520), "Outline Weight")
    outline_w.use_clamp = True

    grain = _noise_4d(nodes, (-1480, 820), "Surface Grain", 18.0, 8.0, 0.62, 0.0)
    grain_scale = _math(nodes, "MULTIPLY", (-1700, 860), "Grain Frequency", value2=3.2)
    bump = _node(nodes, "ShaderNodeBump", (980, 220), "Grain Bump")
    _set_defaults(bump, {"Distance": 0.08, "Filter Width": 0.1})

    _link(links, geometry, "Normal", layer, "Normal")
    links.new(layer.outputs["Facing"], outline_inv.inputs[1])
    links.new(outline_inv.outputs["Value"], outline_pow.inputs[0])
    links.new(outline_pow.outputs["Value"], outline_w.inputs[0])
    _link(links, group_input, "Edge Outline", outline_w, 1)

    _link(links, geometry, "Position", grain, "Vector")
    _link(links, group_input, "Seed", grain, "W")
    _link(links, group_input, "Brush Scale", grain_scale, 0)
    links.new(grain_scale.outputs["Value"], grain.inputs["Scale"])
    _link(links, group_input, "Surface Grain", bump, "Strength")
    links.new(grain.outputs["Factor"], bump.inputs["Height"])
    return outline_w, bump


def _finish_shader(nodes, links, group_output, color_socket, bump, location=(1220, 40)):
    principled = _node(nodes, "ShaderNodeBsdfPrincipled", location, "NPR Surface")
    _set_defaults(
        principled,
        {
            "Metallic": 0.0,
            "Roughness": 0.92,
            "Specular IOR Level": 0.08,
            "Emission Strength": 0.28,
        },
    )
    links.new(color_socket, principled.inputs["Base Color"])
    links.new(color_socket, principled.inputs["Emission Color"])
    links.new(bump.outputs["Normal"], principled.inputs["Normal"])
    links.new(principled.outputs["BSDF"], group_output.inputs["Shader"])
    return principled


def build_five_tone_ink_group():
    """Create or rebuild the Five-Tone Ink Wash shader node group."""
    group = _prepare_group(GROUP_FIVE_TONE)
    nodes = group.nodes
    links = group.links

    group_input = _node(nodes, "NodeGroupInput", (-1960, 40), "Controls")
    group_output = _node(nodes, "NodeGroupOutput", (1480, 40), "Shader")

    geometry, half = _shared_coords_and_light(nodes, links, group_input)
    bleed_amt, brush_amt = _shared_bleed_and_brush(nodes, links, group_input, geometry)
    outline_w, bump = _shared_outline_and_grain(nodes, links, group_input, geometry)

    lit = _math(nodes, "ADD", (-380, 40), "Lit Wash")
    lit.use_clamp = True
    brushed = _math(nodes, "ADD", (-160, 40), "Brushed Wash")
    brushed.use_clamp = True

    tones = _node(nodes, "ShaderNodeMapRange", (60, 40), "Five Tones")
    tones.clamp = True
    tones.interpolation_type = "STEPPED"
    _set_defaults(
        tones,
        {
            "From Min": 0.0,
            "From Max": 0.86,
            "To Min": 0.0,
            "To Max": 1.0,
            "Steps": 4.0,
        },
    )

    tone_mix = _mix_color(nodes, (320, 40), "Ink to Paper")
    outline_mix = _mix_color(nodes, (700, 40), "Ink Contour")

    links.new(half.outputs["Value"], lit.inputs[0])
    links.new(bleed_amt.outputs["Value"], lit.inputs[1])
    links.new(lit.outputs["Value"], brushed.inputs[0])
    links.new(brush_amt.outputs["Value"], brushed.inputs[1])
    links.new(brushed.outputs["Value"], tones.inputs["Value"])

    tone_result = _link_mix(
        links,
        tone_mix,
        tones.outputs["Result"],
        group_input.outputs["Ink / Primary Color"],
        group_input.outputs["Paper / Highlight Color"],
    )
    outlined = _link_mix(
        links,
        outline_mix,
        outline_w.outputs["Value"],
        tone_result,
        group_input.outputs["Ink / Primary Color"],
    )
    _finish_shader(nodes, links, group_output, outlined, bump)
    return group


def build_shanshui_group():
    """Create or rebuild the Blue-Green Shanshui shader node group."""
    group = _prepare_group(GROUP_SHANSHUI)
    nodes = group.nodes
    links = group.links

    group_input = _node(nodes, "NodeGroupInput", (-1960, 40), "Controls")
    group_output = _node(nodes, "NodeGroupOutput", (1680, 40), "Shader")

    geometry, half = _shared_coords_and_light(nodes, links, group_input)
    bleed_amt, brush_amt = _shared_bleed_and_brush(nodes, links, group_input, geometry)
    outline_w, bump = _shared_outline_and_grain(nodes, links, group_input, geometry)

    separate = _node(nodes, "ShaderNodeSeparateXYZ", (-1260, 280), "Normal Split")
    abs_z = _math(nodes, "ABSOLUTE", (-1040, 280), "Abs Up")
    slope = _math(nodes, "SUBTRACT", (-820, 280), "Slope", value1=1.0)
    slope_bleed = _math(nodes, "ADD", (-380, 280), "Slope Wash")
    slope_bleed.use_clamp = True
    slope_brush = _math(nodes, "ADD", (-160, 280), "Slope Grain")
    slope_brush.use_clamp = True

    mineral_ramp = _node(nodes, "ShaderNodeValToRGB", (60, 280), "Mineral Slope")
    mineral_ramp.color_ramp.interpolation = "B_SPLINE"
    ramp_elements = mineral_ramp.color_ramp.elements
    ramp_elements[0].position = 0.0
    ramp_elements[0].color = OCHRE
    ramp_elements[1].position = 1.0
    ramp_elements[1].color = AZURITE
    mid = ramp_elements.new(0.48)
    mid.color = MALACHITE

    ochre_tint = _mix_color(nodes, (60, 40), "Ochre Tint", factor=0.22)
    malachite_tint = _mix_color(nodes, (60, -140), "Malachite Tint", factor=0.16)
    azurite_tint = _mix_color(nodes, (60, -320), "Azurite Tint", factor=0.20)
    ochre_rgb = _node(nodes, "ShaderNodeRGB", (-160, 40), "Ochre")
    malachite_rgb = _node(nodes, "ShaderNodeRGB", (-160, -140), "Malachite")
    azurite_rgb = _node(nodes, "ShaderNodeRGB", (-160, -320), "Azurite")
    ochre_rgb.outputs[0].default_value = OCHRE
    malachite_rgb.outputs[0].default_value = MALACHITE
    azurite_rgb.outputs[0].default_value = AZURITE

    mineral_mix = _mix_color(nodes, (320, 80), "Tinted Mineral")
    shadow_mix = _mix_color(nodes, (540, 40), "Shadow Ink")
    light_mix = _mix_color(nodes, (760, 40), "Paper Light")
    outline_mix = _mix_color(nodes, (980, 40), "Ink Contour")

    lit = _math(nodes, "ADD", (-380, 40), "Lit Slope")
    lit.use_clamp = True
    shadow_amt = _math(nodes, "SUBTRACT", (320, -80), "Shadow Amount", value1=1.0)
    shadow_w = _math(nodes, "MULTIPLY", (540, -80), "Shadow Weight", value2=0.58)
    highlight = _math(nodes, "SUBTRACT", (540, -220), "Highlight Mask", value2=0.58)
    highlight.use_clamp = True
    paper_w = _math(nodes, "MULTIPLY", (760, -220), "Paper Weight", value2=0.85)
    paper_w.use_clamp = True

    _link(links, geometry, "Normal", separate, "Vector")
    links.new(separate.outputs["Z"], abs_z.inputs[0])
    links.new(abs_z.outputs["Value"], slope.inputs[1])
    links.new(slope.outputs["Value"], slope_bleed.inputs[0])
    links.new(bleed_amt.outputs["Value"], slope_bleed.inputs[1])
    links.new(slope_bleed.outputs["Value"], slope_brush.inputs[0])
    links.new(brush_amt.outputs["Value"], slope_brush.inputs[1])
    links.new(slope_brush.outputs["Value"], mineral_ramp.inputs["Factor"])

    _link_mix(links, ochre_tint, None, ochre_rgb.outputs[0], group_input.outputs["Ink / Primary Color"])
    _link_mix(links, malachite_tint, None, malachite_rgb.outputs[0], group_input.outputs["Ink / Primary Color"])
    _link_mix(links, azurite_tint, None, azurite_rgb.outputs[0], group_input.outputs["Ink / Primary Color"])

    # Drive the mineral mix with the slope ramp, then retint toward the ramp color
    # so ochre / malachite / azurite stay slope-driven while Ink still shifts hue.
    mineral_result = _link_mix(
        links,
        mineral_mix,
        mineral_ramp.outputs["Color"],
        next(sock for sock in ochre_tint.outputs if sock.identifier == "Result_Color"),
        next(sock for sock in azurite_tint.outputs if sock.identifier == "Result_Color"),
    )
    malachite_overlay = _mix_color(nodes, (320, -80), "Malachite Band", factor=0.0)
    malachite_window = _math(nodes, "PINGPONG", (60, -500), "Mid Slope Window", value2=0.5)
    malachite_gain = _math(nodes, "MULTIPLY", (320, -500), "Malachite Gain", value2=1.35)
    malachite_gain.use_clamp = True
    links.new(slope_brush.outputs["Value"], malachite_window.inputs[0])
    links.new(malachite_window.outputs["Value"], malachite_gain.inputs[0])
    malachite_result = _link_mix(
        links,
        malachite_overlay,
        malachite_gain.outputs["Value"],
        mineral_result,
        next(sock for sock in malachite_tint.outputs if sock.identifier == "Result_Color"),
    )

    links.new(half.outputs["Value"], lit.inputs[0])
    links.new(bleed_amt.outputs["Value"], lit.inputs[1])
    links.new(lit.outputs["Value"], shadow_amt.inputs[1])
    links.new(shadow_amt.outputs["Value"], shadow_w.inputs[0])
    links.new(lit.outputs["Value"], highlight.inputs[0])
    links.new(highlight.outputs["Value"], paper_w.inputs[0])

    shadowed = _link_mix(
        links,
        shadow_mix,
        shadow_w.outputs["Value"],
        malachite_result,
        group_input.outputs["Ink / Primary Color"],
    )
    lit_color = _link_mix(
        links,
        light_mix,
        paper_w.outputs["Value"],
        shadowed,
        group_input.outputs["Paper / Highlight Color"],
    )
    outlined = _link_mix(
        links,
        outline_mix,
        outline_w.outputs["Value"],
        lit_color,
        group_input.outputs["Ink / Primary Color"],
    )
    _finish_shader(nodes, links, group_output, outlined, bump, location=(1420, 40))
    return group


def _ensure_material(name, group):
    material = bpy.data.materials.get(name)
    if material is None:
        material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    group_node = tree.nodes.new("ShaderNodeGroup")
    group_node.node_tree = group
    group_node.location = (0, 0)
    group_node.width = 280
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    output.location = (340, 0)
    tree.links.new(group_node.outputs["Shader"], output.inputs["Surface"])
    return material


def _assign_material(obj, material):
    if obj.data.materials:
        obj.data.materials[0] = material
        obj.active_material_index = 0
    else:
        obj.data.materials.append(material)


class INKWASH_OT_apply_shader(bpy.types.Operator):
    """Generate and assign an Ink & Wash NPR shader to selected mesh objects"""

    bl_idname = "inkwash.apply_shader"
    bl_label = "Apply Ink & Wash Shader"
    bl_options = {"REGISTER", "UNDO"}

    shader_type: bpy.props.EnumProperty(
        name="Shader",
        items=(
            ("FIVE_TONE", "Five-Tone Ink Wash", "Five-stop Xuan paper ink shading"),
            ("SHANSHUI", "Blue-Green Shanshui", "Slope-driven mineral shanshui shading"),
        ),
        default="FIVE_TONE",
    )

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == "MESH"

    def execute(self, context):
        if self.shader_type == "SHANSHUI":
            group = build_shanshui_group()
            material = _ensure_material(MATERIAL_SHANSHUI, group)
        else:
            group = build_five_tone_ink_group()
            material = _ensure_material(MATERIAL_FIVE_TONE, group)

        targets = [obj for obj in context.selected_objects if obj.type == "MESH"]
        if not targets and context.active_object and context.active_object.type == "MESH":
            targets = [context.active_object]
        if not targets:
            self.report({"WARNING"}, "Select a mesh object to apply the shader")
            return {"CANCELLED"}

        for obj in targets:
            _assign_material(obj, material)

        self.report({"INFO"}, f"Applied {group.name}")
        return {"FINISHED"}


class INKWASH_PT_panel(bpy.types.Panel):
    """3D Viewport sidebar panel for Ink & Wash NPR"""

    bl_label = "Ink & Wash NPR"
    bl_idname = "INKWASH_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Ink & Wash"

    def draw(self, context):
        layout = self.layout
        column = layout.column(align=True)
        five = column.operator("inkwash.apply_shader", text="Five-Tone Ink Wash", icon="MATSHADERBALL")
        five.shader_type = "FIVE_TONE"
        shan = column.operator("inkwash.apply_shader", text="Blue-Green Shanshui", icon="MATSHADERBALL")
        shan.shader_type = "SHANSHUI"
        layout.separator()
        layout.label(text="Shared controls live on the material node group.")


classes = (
    INKWASH_OT_apply_shader,
    INKWASH_PT_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
