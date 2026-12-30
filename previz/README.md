# Previz: free 3D drafts of a scene

This folder makes a low-res draft of a scene on your own computer, with acting, talking faces, cameras and sound. No paid services are used. The scene in it now is the **snack scene** (Scene 26, second half): seven shots, 46 seconds.

Drafts are where we decide movement, faces, cameras and sound. Paid AI video only comes later, using an approved draft as its guide. At this stage we are improving the system, not making final shots.

## Run it

You need Linux with Docker, a graphics card that Vulkan supports (`/dev/dri`), about 15 GB of disk and 24 GB of memory. We have only run it on one Linux machine with an AMD card.

```bash
./previz/setup.sh             # downloads tools and character models into previz/work (ignored by git)
./previz/previz all           # animation, faces, film, sound, every frame, then previz/work/out/draft.mp4
```

Quicker, while you work:

```bash
./previz/previz bake film     # after changing the body animation (faces go stale, see below)
./previz/previz faces film    # after changing a talking face, or the body animation
./previz/previz look 60 220 400          # three stills -> work/out/look.jpg
STEP=2 ./previz/previz draft 288 456     # shot 3 only, every second frame
./previz/previz check                    # elbow folds and bouncing, as numbers
./previz/previz                          # lists every step
```

The draft has effects and forest sound but no voices: our voice track comes from earlier paid video takes and isn't in the repo. If you have one, use `DIALOGUE=voices.wav ./previz/previz sound draft`.

## How it works

| Step | Folder | What it does |
|---|---|---|
| Bodies | `body/` | Poses Mia, Leo, Jetplane and the props 48 times a second. `s26n_anim.py` is the snack scene; the other files are the rigs and helpers it uses. |
| Faces | `face/mia`, `face/leo` | Wraps the USC ICT-FaceKit face onto each child so they can talk, blink and emote. `talk.py` holds the performance: mouth shapes, brows, gaze. |
| Cameras | `camera/` | `cams.py` tries thousands of setups against the animation, scores framing and cuts, and picks a sequence. `snacks_cards.json` says what each shot is about; `snacks.json` is the approved result. Shot 1 in it was adjusted by hand, so running `cameras` again gives a different shot 1. |
| Film | `film/` | `make_film.py` writes the Bloodshot film: the forest from `clearing.blood`, plus props, cameras and characters. |
| Sound | `sound/` | `autofoley.py` reads the animation, finds landings, licks, bites, cloth and bag moves, and renders matching effects with Bloodsynth. |
| Pictures | `render/`, `container/` | Bloodshot renders 640x360 at 8 samples, then Open Image Denoise cleans it. Smaller sizes smear the eyes and save little time. |

Frame numbers per shot (24 a second): 1: 0-143, 2: 144-287, 3: 288-455, 4: 456-623, 5: 624-791, 6: 792-935, 7: 936-1103.

## House rules

These come from the director's notes on earlier drafts.

- **The camera stays still** unless the story gives a reason to move. A move needs a `why` in its card, and holds still before and after.
- **Nobody bounces.** No idle hops or bobbing. Excitement is one clear action, then stillness.
- **Arms never stretch.** Turn the shoulder or move the body to reach. `check` lists elbows folded past 115 degrees.
- **Nothing passes through leaves, props or people**, in 3D or as it looks on screen.
- **Hesitant lines need real pauses**, with acting to match.
- Jetplane is about 30 inches tall sitting, with the top of his head around Leo's chin. This overrides the older character sheets.
- In the Jurassic scenes the kids wear day clothes, as on their turnarounds. Leo's backpack is plain blue with an orange front pocket.
- Look at stills and moving clips before calling a draft done. The numbers miss things.

## Known limits

- It is built around one scene. The bodies, forest, camera scoring and shot list all have snack scene values typed in.
- The code is dense, because it grew through quick experiments. Making it readable is a welcome contribution.
- If you change the body animation, run `faces` again. The faces are joined to the bodies and carry their timing.
- The face build has a time limit inside it, so small details can differ between computers. The bodies and effects come out the same every time on our machine.
- Leo has a small dark mark under his hair when he recoils in shot 3. Mia has a faint seam by her jaw in shot 7.
- Automatic sound has only been tried on this scene.

## Made with

Bloodshot, BloodGrip, Bloodsynth and ICT-FaceKit are MIT licensed. `setup.sh` downloads each at a fixed version, and none of their code is stored here. `container/bloodshot-linux.patch` is our change to Bloodshot, which speeds up characters on Linux.

- [Bloodshot](https://github.com/anomalyco/bloodshot): 3D film renderer
- [BloodGrip](https://github.com/IchoTolotos/bloodgrip): camera moves and cut checks
- [Bloodsynth](https://github.com/LordEmonad/bloodsynth): sound effects
- [ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit): face shapes
