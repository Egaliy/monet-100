# Monet 100: the Blender Python pipeline behind a WebGL gallery

[**100yearsmonet.com**](https://100yearsmonet.com) is a 3D gallery for the 100th anniversary of Claude Monet's death. You walk on water down a long hall past his paintings and end up in a round room with the Water Lilies. It got [Site of the Day on Awwwards](https://www.awwwards.com/sites/monet-100) on 6 December 2026 with a score of 7.26.

I'm [Egor Galiy](https://egor.digital), a design engineer. Monet 100 is a studio project with [übernatural](https://ubernatural.io/), and the Awwwards entry credits the studio and me. My part was the concept, the 3D scene, the design and the front-end. Animorio wrote an [independent breakdown](https://animorio.com/en/journal/monet-100-how-its-made/) of how it was made. This repository holds the Blender Python pipeline that builds the gallery, the scene data it hands to the browser, and renders of the lighting states.

![Monet 100 in the browser](https://egor.digital/assets/blog/monet-100/final.webp)

## Why a pipeline instead of a hand-made model

The gallery is never modelled by hand. Python scripts build it in Blender from the floor plan, bake the light and export one glTF file. When a room looked wrong in the browser, I changed a number in the script and rebuilt the whole scene in one run. That loop let me take the site from a concept render to an Awwwards Site of the Day without a separate 3D team.

| Concept render | First build in the browser | Live site |
|---|---|---|
| ![Concept](https://egor.digital/assets/blog/monet-100/concept.webp) | ![First build](https://egor.digital/assets/blog/monet-100/first-build.webp) | ![Final](https://egor.digital/assets/blog/monet-100/final.webp) |

## The scene

- A straight hall 72.6 m long and 12 m wide, with an 8 m pool down the middle and a stone walkway on each side.
- Nine arched recesses, a vaulted ceiling and a frosted skylight.
- An arch into an oval hall of water lilies at the end.
- Ten painting canvases with clean 0–1 UVs, so the browser can put images or video on them.
- Six lighting states: dawn, noon, afternoon, sunset, twilight and night.

| Dawn | Noon | Sunset |
|---|---|---|
| ![Dawn](renders/dawn.jpg) | ![Noon](renders/noon.jpg) | ![Sunset](renders/sunset.jpg) |

## How it stays fast on a phone

- All the light is baked in Blender, so the browser only displays it and never calculates it.
- Phones get a lighter render path without ambient occlusion, depth of field and bloom.
- The water reflection renders once instead of every frame.
- The pixel ratio is capped at 2.

Google PageSpeed gives the live site 99 for performance on desktop and 100 for accessibility, best practices and SEO.

## What's in this repo

| Path | Contents |
|---|---|
| `pipeline/build_v2.py` | Builds the whole gallery from scratch: architecture, water, paintings, cameras, lights |
| `pipeline/finish_v2.py` | Bakes wall lightmaps for the six lighting states and renders them |
| `pipeline/rebake_v2.py` | Cleans up surfaces and UVs, then rebakes |
| `pipeline/denoise_bakes.py` | Denoises the baked lightmaps |
| `pipeline/export_final.py` | Packs the lightmaps and exports the glTF |
| `pipeline/validate_glb.py` | Checks nodes and animations in the exported file |
| `pipeline/render_tour_v2.py` | Renders a grey blocking tour of the camera path |
| `pipeline/architecture/` | Builds and renders an architecture-only version of the scene |
| `handoff/scene.json` | Camera path, painting placements and dimensions for the web side |
| `handoff/lighting.json` | The six lighting states |
| `textures/` | Textures the build script loads: plaster, sage pool floor, frosted skylight, water normal map |
| `renders/` | Cycles renders of the lighting states |

The `.blend` and `.glb` files and the painting scans are not included.

## Running the pipeline

You need Blender 4.5. Every script finds the repo root from its own location.

```sh
blender --background --python pipeline/build_v2.py
blender --background --python pipeline/finish_v2.py
blender --background --python pipeline/rebake_v2.py
blender --background --python pipeline/denoise_bakes.py
blender --background --python pipeline/export_final.py
python3 pipeline/validate_glb.py
```

## Stack

Blender 4.5 with Python and Cycles baking, glTF, gltf-transform with Meshopt, Three.js, GSAP. I wrote the pipeline scripts together with Claude.

## More

- The full technical breakdown: [How I built Monet 100](https://egor.digital/blog/how-i-built-monet-100/)
- What the Awwwards jury scored: [Awwwards Site of the Day from a design engineer's side](https://egor.digital/blog/awwwards-site-of-the-day-design-engineer/)
- The case study: [egor.digital/work/monet-100](https://egor.digital/work/monet-100/)

Need one person to design and build a 3D or WebGL site? Write to [egor@egor.digital](mailto:egor@egor.digital) or see more work at [egor.digital](https://egor.digital).
