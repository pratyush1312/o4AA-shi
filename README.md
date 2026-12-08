# Absolute Trust · Okta for AI
An interactive SHI partner story about agent discovery and its evidence. The original Work campus, employee rig, Okta Spy, camera rail and thermal printer are preserved in the packed Blender project.

## Run the website
Clone this repository, start the Python 3 presenter, and open the address it prints.

```sh
git clone https://github.com/pratyush1312/o4AA-shi.git
cd o4AA-shi
python3 present.py
```

The website uses local ES modules. From the repository root, `python3 -m http.server 8000 --directory site` is an equivalent development entry point. The globe rotates with pointer input. Scroll through the campus, select a discovery method, and print its evidence. The four source controls accumulate seven distinct records. Reset clears the simulation.

## Resume production
- `blender/Absolute_Trust_Revised.blend` contains the editable full-resolution scene and all packed production textures. The camera, employee, scanner, doors and printer have authored animation on frames 1–240. The display and paper receive dynamic web content.
- `site/discovery-engine.mjs` is the single source for the scenario's explicitly fictional metrics and typed simulated findings. Run `node site/verify.mjs` before changing records.
- `site/interactive.mjs` implements the source-specific interactions, official references, registration review and receipt. `site/editorial.mjs` controls the web narrative and frame selection. `site/screen.mjs` projects interactive HTML buttons onto the physical workstation monitor.
- `render-source/` contains the native render, geographic asset and projection tools. Keep Blender 4.3, Python, Pillow and NumPy available. The bundled Open Image Denoise Python pipeline uses `oidn==0.2.1` on Linux x86-64.
- `site/media/motion/{540,1080,2160}/` holds progressive WebP derivatives and UHD frames. The 2160 tier is rendered at 3840 × 2160. The globe uses licensed public-domain geographic source data.
- The standard public-runner build in `.github/workflows/render-native.yml` produces 12 independent camera batches on isolated build branches. It leaves the live website and repository default branch untouched.
- The original published opening is backed up separately. The private hosted site's access configuration is maintained outside this repository.

## Rebuild camera assets from the packed scene
The following generates native PNGs from the revised scene. Higher sample counts improve path-tracing noise at the cost of render time.

```sh
mkdir -p work/raw
blender -b blender/Absolute_Trust_Revised.blend -o "$PWD/work/raw/####" -F PNG -s 1 -e 240 -a
python3 -m pip install pillow numpy oidn==0.2.1
python3 render-source/encode-motion.py work/raw site/media/motion
blender -b blender/Absolute_Trust_Revised.blend -P render-source/project-monitor.py -- site/media/monitor-corners.mjs
blender -b blender/Absolute_Trust_Revised.blend -P render-source/project-stock.py -- site/media/stock-geometry.js
```

For browser verification, install Python Playwright, provide a Chromium executable and run `python3 qa/check_site.py site --chrome /path/to/chromium --out review-results`. Official Okta documentation is linked on the corresponding simulation screen. Discovery, import and print use local illustrative data.

The Okta marks belong to Okta. The website requests a locally installed Aeonik Pro face when available and provides a system sans-serif fallback. Attribution is in `licenses/`, `site/brand/SOURCE.txt` and `site/world/SOURCE.txt`.
