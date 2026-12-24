# How the films are made

Every film on the profile is a small 3D scene written in Python and rendered by the path tracer in `r.cpp`. The robot, the tiles, the machine and the shop are all code. No stock models or templates.

| File | What it does |
| --- | --- |
| `r.cpp` | The renderer: soft light, reflections, glass, motion blur. Uses Intel Embree for rays and Open Image Denoise for clean pictures |
| `kit.py` | Shapes, materials, colours, camera, easing |
| `robot.py` | The robot and everything he can do |
| `scenes/` | One file per film |
| `film.py` | Previews and renders a scene |
| `comp.py` | Adds the text and saves the AVIF, WebP and still versions |
| `lib.py` | Text as outlines, tile shapes, palette |

## Change something

1. Unpack [Embree 4](https://github.com/RenderKit/embree/releases) and [Open Image Denoise 2](https://github.com/RenderKit/oidn/releases) and set `EMBREE` and `OIDN` to their folders.
2. Build the renderer:

```bash
g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++17 -shared -fPIC \
  -I$EMBREE/include -I$OIDN/include r.cpp -o librender.so \
  -L$EMBREE/lib -L$OIDN/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,$OIDN/lib:$EMBREE/lib -lpthread
```

3. Get the typefaces and Python packages. `rsvg-convert` and FFmpeg must be installed too.

```bash
npm install @fontsource/funnel-display @fontsource/funnel-sans
pip install numpy opencv-python-headless pillow uharfbuzz fonttools brotli
```

4. Preview, render, export:

```bash
python film.py sheet hero     # a contact sheet in sheets/
python film.py film hero      # all frames in frames/hero
python comp.py hero           # finished files in ../assets
```

Typefaces: Funnel Display and Funnel Sans (SIL Open Font License).
