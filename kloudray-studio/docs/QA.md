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

## Bugs this found, now fixed

- "Forest stage 2 and stage 3" made stage 1 again.
- "A dialog box" also made a crate.
- A new person could come without a standing pose, and a new place without ground to stand on.
- Clicking something while a long job was drawing could be undone when that job finished.
- Windows user names with accents, and names in other alphabets, would have lost pictures without a word.
- Opening the app twice let two copies write to the same files. Now the second one shows the first.
- An odd answer from Claude could stop a request instead of being skipped.
- Sculpted houses sank into the ground, a sword swung backwards, and Milo fell off the top of his ladder.

## Not tested

- A live prompt with a real, paid Claude key. The connection, the wrong-key answer from the real address, and everything after the answer are tested.
- Mac. The start file is written for it but nobody has run it.
- Windows without any Python. That path asks before it installs one with winget, and has not been run.
