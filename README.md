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

## Optional Commercial Asset Library

The free add-on stays free. The optional **Ink & Wash NPR Pro Shader & World Suite** is a separate **$29 one-time** commercial library sold on Creem. It is a pure `.blend` Asset Browser pack for Blender 4.2 LTS–5.x, with zero UV maps, zero AI assets, and zero scripts.

![Ink & Wash NPR Pro Shader and World Suite product card showing Three-Distances Shanshui, Song Celadon, Five-Tone Ink, and Blue-Green Shanshui renders](https://nucn5fajkcc6sgrd.public.blob.vercel-storage.com/5424ef62597a4cd13162085d94e0784894f90706d241aaae669435b47b0f9203-rYAvG5cu7aWoacR55Yzbln3k98x3tp.png)

**Get Ink & Wash NPR Pro Shader & World Suite ($29 one-time):** [https://www.creem.io/product/prod_45vAtrL2dfvM9z4kRcDWnn](https://www.creem.io/product/prod_45vAtrL2dfvM9z4kRcDWnn)

The live Creem listing ships `Ink-and-Wash-NPR-Pro-Suite.zip`: 12 dual-engine EEVEE Next and Cycles shaders, plus the Three-Distances Mist World and the Xuan Scroll Compositor. Instant ZIP download after purchase. Refunds follow Creem policy. Pro orders: `support@crismon.studio`.

### The 14 assets

The live Creem listing ships 14 procedural Eastern NPR assets: 12 dual-engine shaders, the Three-Distances Mist World, and the Xuan Scroll Compositor.

1. **Five-Tone Ink Wash** — Five-stop Xuan paper ink shading. The product image labels this look **Five-Tone Ink**. The free add-on also generates this shader.
2. **Blue-Green Shanshui** — Slope-driven mineral ochre, malachite, and azurite shading. The free add-on also generates this shader.
3. **Three-Distances Shanshui** — High-distance, deep-distance, and level-distance landscape shading.
4. **Axe-Cut Cun** — Axe-cut texture-stroke shading.
5. **Moonlit Silver Ink** — Cool silver-ink night shading.
6. **Rippled Water** — Procedural water shading.
7. **Song Celadon** — Celadon glaze shading.
8. **Gold-Flecked Ink** — Gold-flecked ink shading.
9. **Stone Rubbing** — Stone-rubbing shading.
10. **Pro library shader** — Dual-engine EEVEE Next and Cycles shader in the 12-shader set. The live product image names nine shader looks; the remaining three shaders ship in `Ink-and-Wash-NPR-Pro-Suite.zip`.
11. **Pro library shader** — Dual-engine EEVEE Next and Cycles shader in the 12-shader set. The live product image names nine shader looks; the remaining three shaders ship in `Ink-and-Wash-NPR-Pro-Suite.zip`.
12. **Pro library shader** — Dual-engine EEVEE Next and Cycles shader in the 12-shader set. The live product image names nine shader looks; the remaining three shaders ship in `Ink-and-Wash-NPR-Pro-Suite.zip`.
13. **Three-Distances Mist World** — World mist asset named on the live product image.
14. **Xuan Scroll Compositor** — Scroll compositor named on the live product image.

Every Pro shader is built for EEVEE Next and Cycles, with 256×256 embedded Asset Browser previews.

### Free vs Pro

| | Free add-on (this repository) | Free add-on + optional Pro Suite |
|---|---|---|
| Price | Free | $29, one-time purchase on Creem |
| Shaders | 2 procedural shaders: **Five-Tone Ink Wash** and **Blue-Green Shanshui** | Those two looks plus the full 12-shader Pro library |
| World and compositor | Scene world and compositor stay as you set them | **Three-Distances Mist World** and **Xuan Scroll Compositor** |
| Delivery | Blender extension or source build from this repository | Instant ZIP download of `Ink-and-Wash-NPR-Pro-Suite.zip` |
| Asset Browser | Materials generated in the current `.blend` | Pure `.blend` library with drag-and-drop Asset Browser assets |
| UV maps | Zero UV | Zero UV |
| Engines | EEVEE Next and Cycles | EEVEE Next and Cycles |
| External textures | None | None; 256×256 embedded previews |
| Scripts | GPL-3.0 add-on that builds the two free shaders | No scripts in the commercial ZIP |
| Network access | None | Purchase and download happen on Creem |
| License | [GNU GPL v3.0 or later](LICENSE) | Separate commercial ZIP license; the product image marks the pack **Pure .blend · No GPL** |

### Installing the Pro Suite

1. Buy **Ink & Wash NPR Pro Shader & World Suite** at [https://www.creem.io/product/prod_45vAtrL2dfvM9z4kRcDWnn](https://www.creem.io/product/prod_45vAtrL2dfvM9z4kRcDWnn).
2. Download `Ink-and-Wash-NPR-Pro-Suite.zip` from the Creem receipt or customer portal, then unzip it.
3. In Blender 4.2 LTS–5.x, open the Asset Browser, add the unzipped `.blend` library, and drag assets into the scene.
4. Use the Three-Distances Mist World as the scene world and the Xuan Scroll Compositor on the compositor node tree when you want those looks.

The free add-on and the Pro Suite can live in the same Blender install. The add-on keeps generating the two GPL shaders; the Pro ZIP adds the commercial library.

## Support & License

- **License:** [GNU General Public License v3.0 or later](LICENSE) for the free add-on in this repository. The optional Pro Suite is a separate commercial download from Creem.
- **Support:** `support@crismon.studio`

## More from Crismon Studio

- [PPTX Exporter](https://community.obsidian.md/plugins/pptx-exporter), an Obsidian plugin that turns Markdown notes into editable PowerPoint presentations.
- [Moonlit Ink Atlas](https://community.obsidian.md/plugins/moonlit-ink-atlas), an Obsidian plugin that shows your vault as an offline 3D knowledge graph in Oriental ink-wash and moonlit styles.
- [InkHue](https://isaneslctxuy.github.io/inkhue/), a free daily puzzle about traditional Chinese colors.
- [SelfHost Automation Atlas](https://isaneslctxuy.github.io/selfhost-atlas/), a free index of self-hosted automation projects and n8n workflow scenarios.
