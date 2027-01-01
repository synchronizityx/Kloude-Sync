# QA report, 1 January 2027

Milo's Adventure was the test bench: it was made by typing sentences into the app, then played, restyled, exported and abused. Every row was run, none is assumed.

| Test | Where | Result |
|---|---|---|
| `tools/check_studio.py`, 50+ checks: first start, making, naming, styles, filters, versions, Claude stand-in, broken requests, stop, restart, deleted files | Linux, and **a real Windows machine** through `start-studio.bat` | All good |
| Milo made again from his first sentence, compared with the saved Milo over 5 pictures | Linux and Windows | Shape match 100.00%, colour difference 0.00 |
| All 16 styles and all 11 filters tried, each gives a different picture, trying saves nothing | Linux and Windows | All good |
| Milo's slice played from title to ending by a test player, all 3 stages, from the exported page opened straight from disk | Linux, Chrome | Finished in 40 s, 60 frames a second, no errors |
| Every one of the 63 cards clicked, every dialog used, widths from 360 to 1920 | Linux, Chrome | All good |
| The pack imported into a new Godot 4.4.1 project | Linux | All good |
| V1, V2, V2.1 and V2.2 unchanged, file by file | Linux and Windows | All good |

## The Mac version, same day

Run on GitHub's Apple-chip Macs (M1, virtual) with macOS 15.8, 26.7 and 27.0. The test used the ZIP itself, unpacked by the Mac's own Archive Utility and carrying the mark that macOS puts on downloads.

| Test | Result on all three |
|---|---|
| The warning macOS shows, pressing Done, and the Open Anyway button waiting in System Settings with the name of the file | As described in `START HERE.txt` |
| First start by opening the start file, setting itself up in 20 to 25 seconds, Milo's game in Documents, closing Terminal leaves nothing running | All good |
| Folder moved to another place with an accent in its name, started again without Chrome, opens in Safari | All good |
| `tools/check_studio.py`, 56 checks | All good |
| Everybody in the example drawn again on the Mac, against the pictures saved on Linux | Shape match 100%, colour difference 0.25 of 255 |
| Milo made again from his first sentence | Shape match 100.00%, colour difference 0.00 |
| `tools/check_mac.py` in Chrome and in Safari: 63 cards, styles, filters, versions, new game, Make it, the real Claude address with a made-up key, the slice from title to ending | All good |
| Looking at the pictures | Right in Chrome on all three and in Safari on macOS 15. GitHub's virtual Macs cannot paint any page in Safari on macOS 26 and 27, not even one plain sentence, so there only the clicks and the game were checked |

## The packed apps, same day

No Python needed and none of our source files inside. Built by `packaging/studio.spec`, tested as the exact ZIPs on the release page.

| Test | Result |
|---|---|
| Windows: unpacked, started with no Python in reach, `tools/check_studio.py` | 55 of 55 |
| Windows: Microsoft Defender scan of the unpacked folder | No threats found |
| macOS 15.8, 26.7 and 27.0: `tools/check_mac_app.sh`, the ZIP as a fresh download | All good on all three |
| The same three: `tools/check_studio.py` 56, Safari 16, Chrome 16 | All good on all three |
| A live prompt with a real, paid Claude key | Worked, tried by Jonathan on his own Windows 11 laptop |

Not tested: a Mac somebody really owns, macOS 13 and 14, and how Safari looks on macOS 26 and 27.

## Bugs this found, now fixed

- On Macs without a working graphics chip, Safari showed no pictures in the app. It now notices and draws without the chip.
- If Chrome had never been opened on a Mac, its "Are you sure?" question kept the whole app waiting. The app now starts first and opens its window on the side.
- Closing the Terminal window could leave temporary pictures behind.

- "Forest stage 2 and stage 3" made stage 1 again.
- "A dialog box" also made a crate.
- A new person could come without a standing pose, and a new place without ground to stand on.
- Clicking something while a long job was drawing could be undone when that job finished.
- Windows user names with accents, and names in other alphabets, would have lost pictures without a word.
- Opening the app twice let two copies write to the same files. Now the second one shows the first.
- An odd answer from Claude could stop a request instead of being skipped.
- Sculpted houses sank into the ground, a sword swung backwards, and Milo fell off the top of his ladder.

## Not tested

- A Mac somebody really owns. The three above are real Apple chips, but rented and virtual. Pressing Open Anyway asks for the password of the Mac, so the test checked that the button is there and then allowed the file another way.
- macOS 13 and 14. Every part it downloads supports them, but there was no such Mac to run it on.
- Macs with an Intel chip. This version does not support them and says so.
- Windows without any Python. That path asks before it installs one with winget, and has not been run.
