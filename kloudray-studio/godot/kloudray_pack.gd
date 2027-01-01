## Reads a Kloudray asset pack in Godot 4.3 or newer. Copy the whole pack into your project, for example res://pack/.
##
##   const Pack = preload("res://pack/kloudray_pack.gd")
##   var pack := Pack.new("res://pack")
##   var milo := pack.character("milo")          # AnimatedSprite2D with every move; milo.play("run")
##   add_child(pack.stage("forest-1"))           # Parallax2D layers that follow the camera
##   add_child(pack.thing("object/door"))        # Sprite2D, or AnimatedSprite2D when it has several frames
##
## Every sprite is placed by its pivot: a node at (x, y) has its feet, or its base, exactly there.
extends RefCounted

var folder: String
var manifest: Dictionary


func _init(pack_folder: String) -> void:
	folder = pack_folder.trim_suffix("/")
	manifest = JSON.parse_string(FileAccess.get_file_as_string(folder + "/manifest.json"))


func asset(id: String) -> Dictionary:
	for a in manifest.assets:
		if a.id == id:
			return a
	push_error("No asset '%s' in this pack" % id)
	return {}


func picture(a: Dictionary, file: String) -> Texture2D:
	return load("%s/%s/%s" % [folder, a.folder, file])


func _add_frames(to: SpriteFrames, anim: StringName, a: Dictionary) -> void:
	var d: Dictionary = a.data
	if not to.has_animation(anim):
		to.add_animation(anim)
	to.set_animation_speed(anim, maxf(d.fps, 1))
	to.set_animation_loop(anim, d.loop)
	var sheet := picture(a, d.sheet)
	var size := Vector2(d.frame_size[0], d.frame_size[1])
	for i in d.order:
		var t := AtlasTexture.new()
		t.atlas = sheet
		t.region = Rect2(Vector2(int(i) % int(d.columns), int(i) / int(d.columns)) * size, size)
		to.add_frame(anim, t)


func _place(node: Node2D, d: Dictionary) -> void:
	node.set("centered", false)
	node.set("offset", -Vector2(d.pivot[0], d.pivot[1]))
	if d.get("pixel_art", false):
		node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


## One node with every move the character knows.
func character(id: String) -> AnimatedSprite2D:
	var node := AnimatedSprite2D.new()
	node.name = id.capitalize()
	node.sprite_frames = SpriteFrames.new()
	node.sprite_frames.remove_animation("default")
	for a in manifest.assets:
		if a.kind == "animation" and a.data.character == id:
			_add_frames(node.sprite_frames, a.data.animation, a)
			_place(node, a.data)
	return node


## An object, item, effect or menu part.
func thing(id: String) -> Node2D:
	var a := asset(id)
	var node: Node2D
	if a.data.frame_count > 1:
		node = AnimatedSprite2D.new()
		node.sprite_frames = SpriteFrames.new()
		_add_frames(node.sprite_frames, "default", a)
	else:
		node = Sprite2D.new()
		node.texture = picture(a, a.data.frames[0])
	_place(node, a.data)
	return node


## Background layers for a camera. The "front" layer is drawn over the player.
func stage(id: String) -> Node2D:
	var a := asset("scene/" + id)
	var root := Node2D.new()
	root.name = id
	for l in a.data.layers:
		var p := Parallax2D.new()
		p.name = l.name
		p.scroll_scale = Vector2(l.scroll_speed, 1)
		if l.repeats_sideways:
			p.repeat_size = Vector2(l.size[0], 0)
			p.repeat_times = 3
		p.z_index = 50 if l.in_front_of_player else -100 + int(l.order)
		var s := Sprite2D.new()
		s.centered = false
		s.texture = picture(a, l.file)
		p.add_child(s)
		root.add_child(p)
	return root


## The clay letters, for any Label: label.add_theme_font_override("font", pack.font())
func font() -> Font:
	var a := asset("font/clay-letters")
	return load("%s/%s/%s" % [folder, a.folder, a.data.bmfont])


## A menu panel that stretches without bending its corners.
func panel(id := "menu/panel") -> NinePatchRect:
	var a := asset(id)
	var n := NinePatchRect.new()
	n.texture = picture(a, a.data.frames[0])
	for side in ["left", "top", "right", "bottom"]:
		n.set("patch_margin_" + side, int(a.data.nine_patch_margin))
	return n
