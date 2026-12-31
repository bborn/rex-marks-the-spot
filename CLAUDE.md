# Project Instructions for Claude

## CRITICAL: Real Work, Not Documentation

**This project exists to CREATE AN ANIMATED MOVIE, not to generate documentation.**

### What "Done" Actually Means

A task is NOT complete when you have:
- Written a markdown file describing what should be done
- Created placeholder files or templates
- Generated prompts for future use
- Documented a strategy or plan

A task IS complete when you have:
- Created actual deliverables (real images, real 3D models, real video)
- Set up actual accounts/infrastructure that works
- Generated actual content that can be used in the movie
- Built actual integrations that produce output

### When to Ask for Human Help

Some things require human intervention. **ASK CLEARLY** when you need:
- Account creation (social media, API keys, service signups)
- Payment/billing decisions
- Creative direction decisions
- Access to credentials or services you cannot reach

Format: "**HUMAN ACTION NEEDED:** [specific thing you need them to do]"

### Image Generation

For storyboards, concept art, and visual assets:
1. Use the Gemini image generation skill (nano banana) when available
2. Or integrate with available image APIs (DALL-E, Stability AI, etc.)
3. **Generate actual images, not just prompts**

### The Goal

We are making "Fairy Dinosaur Date Night" - an AI-generated animated movie.

Every task should move us closer to having:
- Actual rendered scenes
- Actual character models
- Actual storyboard images
- Actual audio/music
- Actual video output

**If your output is just markdown, you have not completed the task.**

---

## Current Pipeline: Free 3D Drafts First

**Start in `previz/`** (guide: `previz/README.md`). A scene is made as a low-res 3D draft first: body animation, talking faces, automatic cameras, automatic sound. Standard setup for every scene.

- **No paid or final renders for now.** Everything is a cheap iteration while the system improves. Bruno approves the draft of a whole scene before any video is paid for.
- When AI video is used later, the draft is its guide. Fix faults in the draft, not in the prompt: the model copies them.
- Draft at 640x360, 8 samples, denoised. Re-render only changed shots; `STEP=2` is enough for checking movement.
- The camera is a still tripod by default. Move it only for a story reason.
- No idle hops or bobbing. No stretched limbs. Nothing passes through leaves or props.
- If the body animation changes, run `previz faces` again.
- Check stills and motion yourself before showing a draft. Listening is up to Bruno.
- Jetplane is about 30 inches tall sitting, top of his head around Leo's chin. This overrides the sheets.
- Jurassic scenes: Mia and Leo wear the day clothes on their turnarounds. Leo's backpack is plain blue with an orange front pocket.

---

## Project Context

This is the "Fairy Dinosaur Date Night" animated movie production project.

### Key Characters
- **Gabe & Nina** (parents)
- **Mia & Leo** (kid protagonists)
- **Jenny** (the teenage babysitter - dark brown hair, NOT blonde)
- **Ruben** (fairy godfather)
- **Jetplane** (color-farting dinosaur)

All seven characters have locked turnarounds on R2 at `r2:rex-assets/characters/<name>/<name>_turnaround_APPROVED.png` and in the Asset Bible at `r2:rex-assets/asset-bible/characters/`. To inventory characters, run `rclone lsd r2:rex-assets/characters/` - do not rely on this list from memory.

### Key Locations
- Family home (cozy, warm lighting)
- The magic minivan
- Jurassic swamp/jungle
- Cave hideout

## 3D Character Models

- The drafts use existing Mia and Leo body models from R2, downloaded by `previz/setup.sh`. Our own code in `previz/body/` and `previz/face/` poses them and gives them talking faces. Jetplane is built entirely in code (`previz/body/s26_jet.py`).
- Gabe, Nina, Jenny and Ruben have approved turnarounds but no body in the draft pipeline yet. How to make theirs is undecided, so ask Bruno before choosing or paying for a tool.
- Mia has two approved turnarounds: `mia_turnaround_APPROVED.png` (curly hair, most faithful to the design) and `mia_turnaround_APPROVED_ALT.png` (simple wavy ponytail, easier in 3D). Both are in `r2:rex-assets/characters/mia/`.
- The Blender scripts and guides in `scripts/`, `docs/workflows/` and `documentation/` are from the earlier approach. Don't use them for new scenes.

---

## Project Workflow & Reporting Structure

**See `docs/WORKFLOW.md` for the full production workflow guide**, including:
- Three parallel workstreams (Production, Built in Public, Community)
- Task type prefixes (`[design]`, `[generate]`, `[fix]`, etc.)
- Review gates and batch sizes
- Production pipeline phases

### Who Decides

- **Bruno (Director)** - Final creative authority. Sets direction, approves major work, gives feedback on quality and tone.
- **AI agents** - Do the work on a branch and open a PR that clearly explains what changed. Bring decisions and blockers to Bruno. His feedback should inform future work.

### Image Generation Notes

- Rate limits: Gemini image gen needs ~8 sec delays between requests
- Model for image gen: **`gemini-2.5-flash-image`** (minimum) or `gemini-3-pro-image-preview` (preferred)

### Quality Control

- Run QA validation on generated assets before committing
- Check existing feedback before regenerating content
- Don't merge work that doesn't meet quality standards
- When QA flags issues, fix them on the same PR

## Validation Gates - Validate at EVERY Stage (CRITICAL)

The pipeline is self-validating: every stage validates its output against the locked references before the next stage may use it. NEVER generate stage N+1 from unvalidated stage N output.

The chain of gates:
1. Character turnarounds + location plates - the locked Asset Bible (r2:rex-assets/asset-bible/). The source of truth.
2. Storyboard panels - every panel MUST pass validation against the turnarounds (character identity) and the manifest (wardrobe, characters present, key props, location) before any video is generated from it. A failing panel is regenerated (image-to-image from the turnarounds) and re-validated. Only a PASSED panel proceeds.
3. Video shots - every shot is validated against the bible before it can be stitched. Failing shots regenerate within the cost governor's caps, then escalate.
4. Stitched scene - the assembled cut is validated for cross-shot continuity.

Hard rule: before generating from ANY artifact, confirm that artifact passed its validation gate. A storyboard panel is not trusted because it exists - only after it has been validated against the locked turnarounds. Do not skip a gate to save time; a skipped gate is how off-model work reaches the final cut.

### PR Workflow

**IMPORTANT: Fixes go on the SAME PR, not new ones.**

When there's feedback on a PR:
1. Make fixes on the SAME branch
2. Push to update the existing PR
3. Do NOT create a new PR for fixes

This keeps the PR history clean and avoids duplicate/conflicting PRs.

---

## Python Environment

**Use `.venv`, not the system Python.** The system `python3` may
still have `google-genai` 1.61.0, on which every Gemini Omni call fails.

```bash
./scripts/setup_python_env.sh          # create/refresh .venv from requirements.txt
source .venv/bin/activate              # then run scripts normally
# or: .venv/bin/python scripts/video/run_omni_phase06.py ...
```

`requirements.txt` pins `google-genai==2.20.0` exactly. Do not loosen it to a
range - see `docs/research/sdk-migration-decision.md` for why, and re-run
`scripts/test_sdk_compat.py` (offline, $0) after any SDK change.

`client.models.generate_images()` (Imagen) does **not** work on 2.x in Developer
API mode. Use `scripts/genai_compat.py`'s `generate_image()` instead.

---

## Asset Storage (Cloudflare R2)

**DO NOT commit large files (images, video, audio) to git.**

Assets are stored in Cloudflare R2, not in the git repo. This avoids LFS budget issues.

### R2 Configuration

- **Bucket:** `rex-assets`
- **Public URL:** `https://pub-97d84d215bf5412b8f7d32e7b9047c54.r2.dev`
- **Upload tool:** `rclone` (configured as `r2:` remote)

### Uploading Assets

```bash
# Upload a single file
rclone copy output.png r2:rex-assets/characters/family/

# Upload a directory
rclone copy ./generated-images/ r2:rex-assets/characters/family/action-poses/

# Or use the helper script
python scripts/r2_upload.py ./output/ characters/family/
```

### In Generation Scripts

```python
from r2_upload import upload_file, upload_directory

# After generating an image
url = upload_file("output.png", "characters/family/gabe.png")

# After generating multiple images
urls = upload_directory("./output/", "characters/family/action-poses/")
```

### What Goes Where

| Type | Storage | Why |
|------|---------|-----|
| Code, scripts | Git | Version controlled, small |
| Config, docs | Git | Version controlled, small |
| Generated images | R2 | Large, regeneratable |
| Video/audio | R2 | Very large |
| Storyboards | R2 | Many large images |
| 3D models | R2 | Large binary files |

### Referencing Assets

In HTML/docs, use the R2 public URL:
```html
<img src="https://pub-97d84d215bf5412b8f7d32e7b9047c54.r2.dev/characters/family/gabe.png">
```
