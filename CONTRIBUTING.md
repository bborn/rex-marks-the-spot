# Contributing

Help is welcome, from code to character animation to ideas. Bruno directs the film and has the final say on how it looks, sounds and moves.

## Good places to start

- **Get the draft running** by following [previz/README.md](previz/README.md), then open an issue about anything that broke. We have only run it on one Linux machine.
- **Make the previz code work for more than one scene.** Today it is built around the snack scene.
- **Clean up or explain a part of `previz/`.** Much of it is dense experiment code.
- **Fix a known flaw** from the list at the end of the previz guide.

For anything bigger, or anything that changes the story, a character or the look, open an issue first so you don't spend time on something the director would turn down.

## Sending a change

1. Fork the repo and work on a branch.
2. Keep the change to one thing. If you get feedback, push fixes to the same pull request.
3. In the pull request, say what changed and how you checked it. If it affects the picture, attach before and after stills, or a short clip.
4. Don't add images, video, audio or 3D models to git. Attach them to the pull request; a maintainer will upload what we keep.
5. Never commit API keys or passwords.

You don't need any paid account for `previz/`. Many scripts in `scripts/` call paid services, so read one before you run it.

## Finding your way around

- `previz/`: the current way we make scenes. Start here.
- `screenplay/`: the script.
- `asset-bible/`: how characters and places must look.
- `docs/`: the website, research and process notes.
- `scripts/`: older image, video and 3D tools. Some are still used, and many were for one job.

## Rights

The code is under the [MIT license](LICENSE), and code you contribute is too. The screenplay, characters, artwork and film are not covered: they stay all rights reserved.
