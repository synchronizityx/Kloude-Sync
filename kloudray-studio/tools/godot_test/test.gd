## Loads the pack after a clean import and checks it the way a game would use it. Prints ok / FAIL lines and saves pictures.
extends Node2D

const Pack = preload("res://pack/kloudray_pack.gd")
var bad := 0


func say(ok: bool, what: String) -> void:
	bad += 0 if ok else 1
	print(("ok    " if ok else "FAIL  ") + what)


func shot() -> Image:
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


func _ready() -> void:
	var pack := Pack.new("res://pack")
	var files := 0
	var missing := 0
	for a in pack.manifest.assets:
		var d: Dictionary = a.data
		var want: Array = d.get("frames", []) + ([d.sheet] if d.has("sheet") else []) + ([d.icon] if d.has("icon") else [])
		for l in d.get("layers", []):
			want.append(l.file)
		for f in want:
			files += 1
			if pack.picture(a, f) == null:
				missing += 1
	say(missing == 0 and files > 0, "every picture survives a clean import (%d files)" % files)

	# ---- the character
	var who: String = pack.manifest.characters[0].id
	var hero := pack.character(who)
	var moves := hero.sprite_frames.get_animation_names()
	say(moves.size() == pack.manifest.characters[0].animations.size(), "%s arrives with every move: %s" % [who, ", ".join(moves)])
	var sizes := {}
	for m in moves:
		for i in hero.sprite_frames.get_frame_count(m):
			sizes[hero.sprite_frames.get_frame_texture(m, i).get_size()] = true
	say(sizes.size() == 1, "all frames of all moves have one size: %s" % str(sizes.keys()))

	# ---- transparency: a magenta room must show around the character but not through them
	RenderingServer.set_default_clear_color(Color.MAGENTA)
	add_child(hero)
	hero.position = Vector2(960, 700)
	var feet := {}
	for m in ["idle", "walk", "run"]:
		if not m in moves:
			continue
		hero.animation = m
		for i in hero.sprite_frames.get_frame_count(m):
			hero.frame = i
			var im: Image = await shot()
			var low := 0
			var inside := 0
			for y in range(400, 760):
				for x in range(840, 1080, 2):
					var c := im.get_pixel(x, y)
					if absf(c.r - 1.0) + c.g + absf(c.b - 1.0) > 0.35:
						low = maxi(low, y)
						inside += 1
			feet["%s %d" % [m, i]] = low
			if i == 0:
				say(im.get_pixel(842, 480).is_equal_approx(Color.MAGENTA) and inside > 2000, "%s: see-through around, solid inside" % m)
	var stand: Array = feet.values()
	say(stand.max() - stand.min() <= 12 and absi(stand.max() - 700) <= 6, "feet stay on the ground line in every frame (lowest point %d to %d, ground 700)" % [stand.min(), stand.max()])

	# ---- playing in order
	for m in moves:
		hero.play(m)
		var seen: Array[int] = [hero.frame]
		var n := hero.sprite_frames.get_frame_count(m)
		for t in 240:
			await get_tree().process_frame
			if hero.frame != seen[-1]:
				seen.append(hero.frame)
			if seen.size() >= n:
				break
		say(seen == range(n), "%s plays frames in order: %s" % [m, str(seen)])

	# ---- the stage
	var cam := Camera2D.new()
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	add_child(cam)
	cam.make_current()
	var sid := ""
	for a in pack.manifest.assets:
		if a.kind == "scene":
			sid = a.data.asset
	hero.visible = false
	var stage := pack.stage(sid)
	add_child(stage)
	await get_tree().process_frame
	await get_tree().process_frame
	var layers: Array = pack.asset("scene/" + sid).data.layers
	var at := {}
	for l in layers:
		at[l.name] = stage.get_node(l.name).get_global_transform_with_canvas().origin.x
	var a_shot: Image = await shot()
	var pink := 0
	for y in range(0, 1080, 9):
		for x in range(0, 1920, 9):
			if a_shot.get_pixel(x, y).is_equal_approx(Color.MAGENTA):
				pink += 1
	say(pink == 0, "the stage covers the whole screen")
	cam.position.x = 400
	for i in 3:
		await get_tree().process_frame
	var right := true
	var moved := []
	for l in layers:
		var d: float = at[l.name] - stage.get_node(l.name).get_global_transform_with_canvas().origin.x
		d = fposmod(d, l.size[0])
		moved.append("%s %d" % [l.name, d])
		right = right and absf(d - 400.0 * l.scroll_speed) < 1.5
	say(right, "camera moves 400 px, layers move at their own speed: " + ", ".join(moved))
	cam.position.x = 1920 / 0.55 - 700  # the middle layer's joint is on screen now
	for i in 3:
		await get_tree().process_frame
	var joint: Image = await shot()
	pink = 0
	for y in range(0, 1080, 9):
		for x in range(0, 1920, 9):
			if joint.get_pixel(x, y).is_equal_approx(Color.MAGENTA):
				pink += 1
	say(pink == 0, "no gap where the background repeats")
	joint.save_png("user://joint.png")

	# ---- everything together, like a game
	cam.position.x = 0
	var ground := 1080.0 - 128.0
	var t: Dictionary = {}
	for a in pack.manifest.assets:
		if a.kind == "tiles":
			t = a
	for x in 16:
		for row in [["ground_mid", 0]]:
			var s := Sprite2D.new()
			s.centered = false
			s.texture = pack.picture(t, t.data.tiles[row[0]].file)
			s.position = Vector2(x * 128 - 20, ground)
			add_child(s)
	for p in [["platform_left", 0], ["platform_mid", 1], ["platform_mid", 2], ["platform_right", 3]]:
		var s := Sprite2D.new()
		s.centered = false
		s.texture = pack.picture(t, t.data.tiles[p[0]].file)
		s.position = Vector2(880 + p[1] * 128, 560)
		add_child(s)
	var placed := 0
	for p in [["object/door", 1640, ground + 4, 0], ["object/chest", 1260, 580, 4], ["object/crate", 330, ground + 4, 0]]:
		var n := pack.thing(p[0])
		n.position = Vector2(p[1], p[2])
		if n is AnimatedSprite2D:
			n.frame = p[3]
		add_child(n)
		placed += 1
	for i in 5:
		var c := pack.thing("item/coin")
		c.position = Vector2(950 + i * 62, 470)
		c.frame = i
		add_child(c)
		placed += 1
	say(placed == 8, "objects and pickups can be placed one by one")
	hero.visible = true
	remove_child(hero)
	add_child(hero)
	hero.position = Vector2(640, ground + 4)
	hero.play("run")
	hero.pause()
	hero.frame = 1
	if "backflip" in moves:
		var b: AnimatedSprite2D = hero.duplicate()
		b.position = Vector2(1060, 580)
		add_child(b)
		b.animation = "backflip"
		b.frame = 3
	var ui := CanvasLayer.new()
	add_child(ui)
	for p in [["menu/bar_frame", 200, 70], ["menu/bar_health", 200, 70]]:
		var n := pack.thing(p[0])
		n.position = Vector2(p[1], p[2])
		ui.add_child(n)
	var l := Label.new()
	l.text = "Milo's Adventure"
	l.add_theme_font_override("font", pack.font())
	l.add_theme_font_size_override("font_size", pack.asset("font/clay-letters").data.size)
	l.position = Vector2(760, 24)
	ui.add_child(l)
	await get_tree().process_frame
	await get_tree().process_frame
	say(l.size.x > 250, "the clay letters work as a Godot font (title is %d px wide)" % l.size.x)
	var game: Image = await shot()
	game.save_png("user://game.png")
	print("ALL GOOD" if bad == 0 else "%d PROBLEM(S)" % bad)
	get_tree().quit(bad)
