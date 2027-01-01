# KLOUDRAY STUDIO

**Say what your game needs. It makes it, names it and remembers it.** Characters that always look the same, creatures, places, objects, menus and letters, saved on your own computer. Then try styles and filters on them, and press **Play it** to run around in what you made.

It opens with a finished example, **Milo's Adventure**: a small playable game made entirely by typing sentences into this app.

## Start

**Windows 10 or 11:** double-click `start-studio.bat`. The first start downloads a few hundred MB and takes some minutes. After that it opens in seconds.

**Mac with an Apple chip (M1 or newer), macOS 13 or newer:** double-click `start-studio.command`.

- The first time, macOS says "start-studio.command" Not Opened, because it does not come from a registered Apple developer. Press **Done**, not the blue Move to Trash. Open System Settings, Privacy & Security, scroll down and press **Open Anyway**. macOS asks for your Mac password to confirm. This is once only. Do it only if you got the file from somebody you trust.
- If it asks whether Terminal may use your Documents (or Downloads) folder, press Allow. That is where your games are saved.
- The first start downloads about 150 MB into this folder, including its own Python. It installs nothing on your Mac. To remove it all, delete this folder.

**Linux:** `./studio.sh`

Everything you make is saved in `Documents/Kloudray`, one folder per game. Updating or deleting this program never touches it.

## Use

1. **Type what you want and name it.** "A robot named Tock with a red scarf who can run and jump." "Cave stage 2 at night." "A chest, a door and some coins."
2. **Ask for more, any day.** "Give Tock a backflip." Tock keeps his face, clothes and colours. They are saved as a design, not redrawn from memory.
3. **Tap something, then tap a style or a filter.** You see it right away and nothing is saved until you say so. Save it for one picture, for everything that character does, or for the whole game. Every save is a new version, and the old ones stay.
4. **Play it.** A small platform level built from whatever the game has so far. It works with a keyboard or on a phone.
5. **Export game pack.** Every picture, a list of what is what, a Godot 4 importer and the playable page, in one ZIP.
6. **New game** starts fresh. Your other games stay as they are.

## With Claude, or without

Without Claude it knows a fixed list of words: people, clothes, 13 moves, gear, four kinds of places, objects, items, effects, menus, and four creatures (slime, bat, beetle, dragon). Words it does not know, it tells you.

Press **Connect Claude** and it understands anything you type, and can sculpt new things that are in no list: monsters, vehicles, food, houses. It needs your own API key from [platform.claude.com](https://platform.claude.com/settings/keys), which is paid separately from a Claude subscription. Set a monthly limit there. The app shows roughly what you have used.

Your key is kept outside the game folders (`.kloudray` in your user folder), encrypted for your Windows user, or in a file only your own user can read on a Mac, and sent to Anthropic only. Claude sends back a plan, never pictures or program code. Every step of the plan is checked before anything is made. The pictures are always made here, by the engine.

## What is tested, and what is not

- `python3 tools/check_studio.py` uses the whole app like a person, and tries to break it. Results are in [docs/QA.md](docs/QA.md).
- The Claude connection is tested against a stand-in that replays one saved plan, and against the real address with a wrong key. **It has not been run with a real paid key yet.** Bolete the mushroom knight and his stump house in the example came from that saved plan, which Claude wrote.
- Sculpted things are made of simple shapes. Expect charming clay toys, not fine anatomy. Ask again or pick a stronger Claude if one comes out odd.
- Creatures have four moves: idle, move, attack, hurt. People have thirteen.
- Styles with an orange edge are lit again for every picture, so saving one for a long animation takes minutes.

## Under the hood

The V2.2 engine, [described here](docs/ENGINE.md), plus `kloudray2/studio` (styles and filters on saved art, creatures, the prompt reader, the playable page) and `app` (the window). It is its own copy: V1, V2, V2.1 and V2.2 are locked, and the self-test checks that none of their files changed.
