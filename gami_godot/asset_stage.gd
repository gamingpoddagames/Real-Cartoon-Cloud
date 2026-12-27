extends Node3D
class_name GamiAssetStage

# Imported artwork is deliberately separate from procedural test geometry.
var clips: Dictionary = {}
func mount_asset(path: String, parent: Node3D, at: Vector3, size: float = 1.0, yaw: float = 0.0) -> Node3D:
	if not ResourceLoader.exists(path):
		push_error("Required artwork missing: " + path)
		return null
	var packed := load(path) as PackedScene
	if packed == null:
		push_error("Artwork is not a scene: " + path)
		return null
	var model := packed.instantiate() as Node3D
	if model == null:
		return null
	parent.add_child(model)
	model.position = at
	model.scale = Vector3.ONE * size
	model.rotation.y = yaw
	return model

func find_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for child in node.get_children():
		var result := find_player(child)
		if result != null:
			return result
	return null

func play_clip(model: Node3D, requested: String, loop: bool = true) -> bool:
	var player := find_player(model)
	if player == null:
		push_error("No skeletal animation player in " + model.name)
		return false
	for clip in player.get_animation_list():
		if requested.to_lower() in clip.to_lower():
			var animation := player.get_animation(clip)
			animation.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
			player.play(clip, 0.2)
			return true
	push_error("Missing animation: " + requested)
	return false
