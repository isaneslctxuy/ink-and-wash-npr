# Ink & Wash NPR

100% procedural, zero-UV Eastern ink-wash and mineral-pigment NPR shaders for **Blender 4.2 LTS–5.x**, built for both **EEVEE Next** and **Cycles**.

## Free Open-Source Add-on (GPL-3.0)

This repository hosts the free **Ink & Wash NPR** Blender add-on. It generates two complete procedural NPR shaders in one click from the 3D Viewport Sidebar (`N > Ink & Wash`) with zero external textures, zero `Shader to RGB` dependency, and zero network access:

1. **Five-Tone Ink Wash** — Five-stop Xuan paper ink shading with organic wash bleed and contour outlines.
2. **Blue-Green Shanshui** — Slope-driven mineral ochre, malachite, and azurite shanshui shading.

### Unified Control Interface

Every shader exposes the same seven shared controls plus `Light Direction` so you can swap looks without rewiring your node tree:

| Socket | What It Controls |
|---|---|
| `Ink / Primary Color` | Base ink or mineral pigment hue |
| `Paper / Highlight Color` | Xuan paper highlight and negative-space tone |
| `Brush Scale` | Procedural stroke or grain frequency |
| `Edge Outline` | View-angle ink contour weight |
| `Wash Bleed` | Multi-octave noise distortion along tone boundaries |
| `Surface Grain` | Procedural bump tactility |
| `Seed` | Deterministic 4D noise offset |
| `Light Direction` | Direction used for the stylized light and shadow split |

### Installing the Free Add-on

- **From Blender Extensions (Blender 4.2+):** Open `Edit > Preferences > Get Extensions`, search for **Ink & Wash NPR**, and click **Install**.
- **From Source:** Build with `blender --command extension build` and install via `Edit > Preferences > Extensions > Install from Disk`.

## Support & License

- **License:** [GNU General Public License v3.0 or later](LICENSE).
- **Support:** `support@crismon.studio`
