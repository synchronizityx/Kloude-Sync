# A Kloudray asset pack

Plain PNG files plus JSON. Nothing here needs Kloudray to run.

- `manifest.json` lists everything: the project's look, its characters, and every asset with its folder and data.
- `characters/<name>/<move>/` has a sprite sheet, single frames and a JSON file. `reference.png` is the official picture of the character, `character.json` is who they are.
- `objects`, `items`, `effects`, `menus`, `tiles`, `fonts`, `scenes` work the same way.

**Sprite data:** `frame_size`, `frame_count`, `columns`, `rows`, `order` (left to right, then down), `fps`, `loop`, `pivot` (pixels from the top left of a frame: the point that stands on the ground), `note`.

**Scene data:** `layers` from back to front with `scroll_speed` (1 moves with the ground), `repeats_sideways`, `size`, `in_front_of_player`. `ground_line` is where feet stand, as a share of the height from the top.

**Scale:** everything in one pack uses the same pixels per metre, so characters, doors and platforms fit together as they are. One tile is one metre.

## Godot 4.3 or newer

Copy this folder into the project, for example as `res://pack/`, then:

```gdscript
const Pack = preload("res://pack/kloudray_pack.gd")
var pack := Pack.new("res://pack")
var hero := pack.character("milo")
hero.play("run")
add_child(pack.stage("forest-1"))
add_child(hero)
```

Or build your own scenes from the PNG files: cut the sheet into `columns` x `rows`, switch Centered off, and set Offset to minus the pivot. Moves are drawn in place, facing right. Flip the node for left.
