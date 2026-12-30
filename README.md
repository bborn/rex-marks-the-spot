# Rex Marks the Spot

AI-orchestrated animated movie production for **"Fairy Dinosaur Date Night"**

## Synopsis

Two kids, Mia and Leo, must rescue their parents after they accidentally drive through a time warp and get stranded in the Jurassic era. With help from a depressed fairy godfather named Ruben and a lovable dinosaur named Jetplane (who farts colors), they embark on an adventure through prehistoric time.

## Where things stand

We are still building the system that makes the film, not final shots. The current test is the **snack scene**: seven shots, 46 seconds, as a free low-res 3D draft with acting, talking faces, chosen cameras and automatic sound.

**[Make the draft yourself](previz/README.md)** · **[Contribute](CONTRIBUTING.md)**

## How a scene gets made

1. **Draft it in 3D, for free.** `previz/` animates the characters, picks the cameras, adds sound and renders a low-res draft on our own machine.
2. **The director reviews the draft.** Movement, faces, cameras and timing get fixed here, where changes cost nothing.
3. **Restyle it with AI video, later.** Tests with Gemini Omni showed that it copies a draft's staging closely, so mistakes are fixed in the draft and not in the prompt. We aren't paying for final shots yet.

## Project Structure

```
rex-marks-the-spot/
├── previz/        # Current pipeline: 3D drafts with faces, cameras and sound
├── screenplay/    # The script
├── asset-bible/   # How characters and places must look
├── storyboards/   # Storyboard notes and data
├── scripts/       # Older image, video, 3D and validation tools
├── docs/          # Website, research and process notes
└── CLAUDE.md      # Instructions for AI agents working here
```

New images, video, audio and 3D models go to Cloudflare R2, not git.

## How We Work

This isn't a typical animation project — there's no render farm full of humans. The entire production is orchestrated by AI agents managed through [TaskYou OS](https://github.com/taskyou/taskyou-os).

A human director (Bruno) sets creative direction and makes final calls. A GM agent (Claude Code) breaks that vision into concrete tasks — storyboard panels, 3D models, video clips, code. Worker agents running on a Linux server pick up those tasks and execute them autonomously, producing real assets. TaskYou handles the queuing, agent sessions, and orchestration that keeps the whole thing moving.

The result: a production pipeline where dozens of tasks can run in parallel, each agent working in its own isolated git worktree, pushing PRs when done.

## Tools & Pipeline

| Tool | Role |
|------|------|
| [TaskYou OS](https://github.com/taskyou/taskyou-os) | Task orchestration — queuing, agent sessions, worktrees |
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | GM agent that coordinates work + worker agents that execute tasks |
| [Bloodshot](https://github.com/anomalyco/bloodshot) | Renders the 3D drafts |
| [BloodGrip](https://github.com/IchoTolotos/bloodgrip) | Camera moves and cut checks |
| [Bloodsynth](https://github.com/LordEmonad/bloodsynth) | Sound effects and ambience, timed from the animation |
| [ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit) | Face shapes behind the talking faces |
| Gemini | Image generation (storyboards, concept art, visual assets) |
| [Meshy](https://www.meshy.ai) | 3D model generation and auto-rigging from 2D concept art |
| Gemini Omni | Restyles approved drafts into finished-looking video (tests only so far) |
| [Blender 4.x](https://www.blender.org) | Earlier 3D scenes and model work |
| [Cloudflare R2](https://www.cloudflare.com/developer-platform/r2/) | Asset storage (images, video, 3D models — kept out of git) |

## Characters

- **Gabe & Nina** - The parents
- **Mia & Leo** - The kid protagonists  
- **Ruben** - Fairy godfather
- **Jetplane** - Color-farting dinosaur companion

## License

The code is under the [MIT license](LICENSE). The screenplay, characters, artwork and film are all rights reserved. Screenplay by Bruno Bornsztein.
