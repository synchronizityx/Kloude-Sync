# Kloudray, for Claude

Kloudray draws original 2D game art from code: characters that stay the same, animations, objects, creatures, layered stages, and a playable page made of them. It is by RGN Studioz / SynchronizityX. The person who gave you this wants to make game art by talking to you. You plan and run it; they only describe what they want.

It needs code execution. It needs no API key, no internet and no account.

## Start
1. Unpack the ZIP into a folder you can write to, and go there.
2. `python3 kloudray.py list` shows Milo's example game. `python3 kloudray.py show milo` makes a picture of him.
3. Tell the person in two or three sentences what they can ask for, show them Milo, and ask what they want to make.

## Make something
1. `python3 kloudray.py new "Their game"` once per game. `--look` sets the style of everything in it (storybook, ink, soft, pixel16).
2. `python3 kloudray.py guide` tells you exactly how to write a plan, with everything that exists and how to sculpt what does not. Read it before your first plan, and again after the cast changes.
3. Write the plan to a file yourself and run `python3 kloudray.py make plan.json`.
4. If it says PAUSED, run `python3 kloudray.py go` until it says ALL DONE.
5. **Look at the result before you talk about it:** `show` makes a picture, open it. If a sculpted thing floats, sinks or is hard to recognise, give it a better recipe under a new name and `hide` the bad one.
6. Show the person: `gif` for something that moves, `show` for the rest.

Start small: one character with idle and run is a good first answer. One animation or object takes seconds, a stage takes the longest. `--quality draft` is faster.

## Then
- `looks`, `try` and `apply` change styles and filters. Every version is kept; `use` goes back.
- `play` makes one web page with the game in it. It needs a character with idle and run or walk, and at least one place. Arrow keys and space, or the buttons on a phone.
- `pack` makes a ZIP for a game engine, with an importer for Godot 4.
- **`save` before the chat ends,** and give them the file. This workspace is not kept for ever. In a new chat they attach this ZIP and their save file, and you run `load`.

Finished files land in `/mnt/user-data/outputs` when that folder exists, otherwise in `finished`.

## Rules
- Use this tool to draw. Do not replace its art with pictures you draw some other way without saying so.
- Never recreate somebody who exists already. Use their exact name and they stay the same.
- Everything must be original. If they ask for somebody else's character, make a different one for the same role and say so.
- Say what really happened. If something was LEFT OUT or NOT made, tell them.
