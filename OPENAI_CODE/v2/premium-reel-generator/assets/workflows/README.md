# Optional ComfyUI workflows

The studio engine can call a local ComfyUI server without tying the product to one model.
Export an API-format workflow and save it as:

- `image_api.json` for generated stills
- `video_api.json` for generated video

The adapter replaces these exact string tokens anywhere in the workflow JSON:

- `__PROMPT__`
- `__NEGATIVE__`
- `__SEED__`
- `__WIDTH__`
- `__HEIGHT__`
- `__FRAMES__`

Only use models and workflows whose licenses permit the intended commercial use. When no
workflow is present, Claude is told not to plan generated-image or generated-video shots.
