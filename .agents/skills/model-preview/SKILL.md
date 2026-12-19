---
name: model-preview
description: Show a SolidCraft design from this repo as an interactive 3D viewer inline in the thread. Use after creating or changing a model, and when asked to show, view or preview a model in 3D.
---

# Model preview

Builds one self-contained WebGL page from a **saved** design and renders it in the thread. The page reads the design file through `solidcraft-cli` and never edits it.

## Steps

1. **Save first.** The viewer shows the persisted design file, not unsaved MCP state. If the MCP session can only save into its sandbox, copy the saved file into `models/<family>/` and point the builder at that copy. Done when the design file on disk holds the geometry you want to show.
2. **Build** from the repository root:
   ```sh
   uv run -q --no-project --with numpy --with fast-simplification \
     python .agents/skills/model-preview/scripts/build_viewer.py models/<family>/<design>.solidcraft
   ```
   - The builder prints the HTML path, then a JSON line with `triangles`, `source_triangles`, `bytes` and `timeline_errors`.
   - By default it shows every visible body. Add `--bodies NAME ...` to focus on the changed parts of a large assembly.
   - Other options are in `--help`: `--title`, `--bed MM` (256 by default, `0` hides the bed), `--out` and `--budget`.
   - Plain `python3` also works, but it decimates with coarser vertex clustering.
   - Done when the HTML path prints and `timeline_errors` is empty, or each error is one you already know about.
3. **Check** the page with `html_preview` on that path. Done when the screenshot shows the model filling the canvas and the line under the legend has no `Viewer error` or `WebGL` message. Console warnings about SwiftShader and "GPU stall" are harmless.
4. **Show** the page with `html_render`, using the same path, the title `<design> (3D)` and `height` set to the preview's `contentHeight`.
   - In the reply, link the HTML file.
   - If `triangles` is less than `source_triangles`, say the preview is decimated.
   - Skip describing the page.
   - If the T3 html tools are unavailable, give the HTML path to open in a browser instead.

## What the viewer shows

- **Pose:** bodies appear in their saved coordinates with Z up. Printable parts are therefore shown in their print pose.
- **Section:** the button cuts away the half facing the camera, through each body's own bounding-box centre. Flat pale areas are cut solid, and shaded areas are inside surfaces.
- **Bed:** a square plate at z = 0, centred under the model. It starts visible only when the model sits on z = 0 and fits on it. The default size, 256 mm, is the Elegoo Centauri Carbon plate.
- **Legend:** click a body to hide it. With more than 12 bodies the legend shows names only and scrolls. Sizes and volumes appear on hover.

## Limits

- **Size:** the default `--budget` of 480 KB stays under the 512 000-character limit of inline `html`. The builder decimates the meshes until the page fits.
- **Accuracy:** the preview is a visual check, not a measurement. Measure with SolidCraft, or with the exported STLs.
- **Reference geometry:** shapes outside the design, such as a mating part from a datasheet, need either a body in the design or a one-off copy of `scripts/viewer.html` under `.codex-tmp/`.
