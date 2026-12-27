extends Node3D
# Spatial prototype: world coordinates in metres, Y up.
var actors: Array[Dictionary] = []
var asset_stage = preload("res://asset_stage.gd").new()
var asset_root := "res://assets/"
var clock := 0.0
var capture_dir := ""
var capture_frame := 0
var capture_pending := false
var camera: Camera3D
var rng := RandomNumberGenerator.new()
func material(color: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.95
	return m
func shape(parent: Node3D, mesh: Mesh, pos: Vector3, color: Color) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = material(color)
	parent.add_child(n)
	n.position = pos
	return n
func box(parent: Node3D, pos: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var m := BoxMesh.new()
	m.size = size
	return shape(parent,m,pos,color)
func sphere(parent: Node3D,pos: Vector3,size: Vector3,color: Color) -> MeshInstance3D:
	var m := SphereMesh.new()
	m.radial_segments = 12
	m.rings = 8
	var n := shape(parent,m,pos,color)
	n.scale = size
	return n
func limb(parent: Node3D,a: Vector3,b: Vector3,r: float,color: Color) -> MeshInstance3D:
	var m := CylinderMesh.new()
	m.top_radius = r * 0.8
	m.bottom_radius = r
	m.height = a.distance_to(b)
	var n := shape(parent,m,(a+b)/2,color)
	n.quaternion = Quaternion(Vector3.UP,(b-a).normalized())
	return n
func house(p: Vector3, z: float):
	if ResourceLoader.exists(asset_root + "house.glb"):
		asset_stage.mount_asset(asset_root + "house.glb", self, p, z)
		return
	var n := Node3D.new()
	add_child(n)
	n.position = p
	n.scale = Vector3.ONE*z
	box(n,Vector3(0,1.2,0),Vector3(4,2.4,3),Color("#c49362"))
	for sign_x in [-1,1]:
		var roof := box(n,Vector3(sign_x*1.12,2.95,0),Vector3(2.65,.17,3.7),Color("#925038"))
		roof.rotation.z = -sign_x*0.48
		for j in range(18):
			var tile := box(n,Vector3(sign_x*1.12,3.04,-1.7+j*.2),Vector3(2.65,.07,.055),Color("#a76142"))
			tile.rotation.z = -sign_x*.48
	box(n,Vector3(0,.9,1.51),Vector3(.85,1.8,.08),Color("#503b2a"))
	for x in [-1.3,1.3]:
		box(n,Vector3(x,1.4,1.52),Vector3(.65,.65,.09),Color("#594633"))
func palm(p: Vector3,h: float):
	if ResourceLoader.exists(asset_root + "palm.glb"):
		asset_stage.mount_asset(asset_root + "palm.glb", self, p, h / 6.0)
		return
	var top := p+Vector3(.45,h,0)
	limb(self,p,top,.16,Color("#90734e"))
	for j in range(10):
		var a := j*TAU/10
		var d := Vector3(cos(a),0,sin(a))
		for k in range(1,9):
			var u := k/9.0
			var q := top+d*h*.45*u+Vector3.UP*(sin(u*PI)*.65-u*.6)
			for side in [-1,1]:
				var v := d.rotated(Vector3.UP,side*.85)
				var leaf := sphere(self,q+v*.27,Vector3(.15,.055,.7*(1-u)+.2),Color("#4e803d"))
				leaf.rotation.y = atan2(v.x,v.z)
func road(points: Array[Vector3], width: float):
	for i in range(points.size()-1):
		var a := points[i]
		var b := points[i+1]
		var n := box(self,(a+b)/2+Vector3.UP*.015,Vector3(width,.03,a.distance_to(b)+.2),Color("#b89a6b"))
		n.rotation.y = atan2(b.x-a.x,b.z-a.z)
func person(p: Vector3, route: Array[Vector3], farmer: bool):
	var n := Node3D.new()
	add_child(n)
	n.position = p
	var asset := asset_root + ("farmer.glb" if farmer else "villager.glb")
	if ResourceLoader.exists(asset):
		var model: Node3D = asset_stage.mount_asset(asset,n,Vector3.ZERO)
		if model != null:
			asset_stage.play_clip(model,"walk")
			actors.append({"node":n,"route":route,"index":0,"joints":[],"phase":0.0})
			return
	var skin := Color("#a86c44")
	var cloth := Color("#e4d6b5") if farmer else Color("#477a9c")
	sphere(n,Vector3(0,1.72,0),Vector3(.30,.37,.29),skin)
	sphere(n,Vector3(0,1.85,-.04),Vector3(.31,.22,.29),Color("#302820"))
	for x in [-.065,.065]:
		sphere(n,Vector3(x,1.75,.135),Vector3(.035,.025,.025),Color("#302820"))
	sphere(n,Vector3(0,1.23,0),Vector3(.48,.65,.29),skin if farmer else cloth)
	box(n,Vector3(0,.87,0),Vector3(.43,.36,.29),cloth)
	var joints: Array[Node3D] = []
	for side in [-1,1]:
		for arm in [false,true]:
			var pivot := Node3D.new()
			n.add_child(pivot)
			pivot.position = Vector3(side*(.28 if arm else .13),1.43 if arm else .79,0)
			var length := .57 if arm else .76
			limb(pivot,Vector3.ZERO,Vector3(0,-length,0),.065 if arm else .085,skin if arm or farmer else cloth)
			if not arm:
				box(pivot,Vector3(0,-length,.065),Vector3(.14,.10,.24),skin if farmer else Color("#49382b"))
			joints.append(pivot)
	actors.append({"node":n,"route":route,"index":0,"joints":joints,"phase":0.0})
func _ready():
	add_child(asset_stage)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture="):
			capture_dir = arg.trim_prefix("--capture=")
			DirAccess.make_dir_recursive_absolute(capture_dir)
	rng.seed = 1927
	box(self,Vector3(0,-.2,0),Vector3(240,.4,240),Color("#668448"))
	var main: Array[Vector3] = [Vector3(0,0,32),Vector3(-2,0,8),Vector3(1,0,1),Vector3(3,0,-6),Vector3(0,0,-32)]
	road(main,3.5)
	var cross: Array[Vector3] = [Vector3(-15,0,1),Vector3(1,0,1),Vector3(15,0,-2)]
	road(cross,2.8)
	house(Vector3(-7,0,-5),1.1)
	house(Vector3(8,0,-9),.9)
	house(Vector3(-5,0,-16),.8)
	for p in [Vector3(-11,0,4),Vector3(10,0,5),Vector3(-9,0,-12),Vector3(13,0,-10)]:
		palm(p,rng.randf_range(5,7))
	for i in range(22):
		var x := rng.randf_range(-30,30)
		var z := rng.randf_range(-30,-21)
		var h := rng.randf_range(3.5,7.0)
		limb(self,Vector3(x,0,z),Vector3(x,h,z),.24,Color("#71583b"))
		for j in range(12):
			var angle := j*TAU/12
			var q := Vector3(x+cos(angle)*rng.randf_range(.5,2.4),h+rng.randf_range(-.8,1.5),z+sin(angle)*rng.randf_range(.5,2.4))
			sphere(self,q,Vector3(2.3,1.7,2.1),Color("#42683c").lerp(Color("#76944c"),rng.randf()))
	for i in range(3):
		for j in range(3):
			var p := Vector3(10+i*5,0,8+j*4)
			box(self,p+Vector3.UP*.025,Vector3(4.7,.05,3.7),Color("#81977a"))
			box(self,p+Vector3(0,.13,2),Vector3(5,.26,.35),Color("#9a8353"))
			for k in range(180):
				var q := p+Vector3(rng.randf_range(-2,2),.05,rng.randf_range(-1.5,1.5))
				limb(self,q,q+Vector3(.07,.3,.04),.018,Color("#527c32"))
	var well := Node3D.new()
	add_child(well)
	well.position = Vector3(-7,0,5)
	for j in range(20):
		var a := j*TAU/20
		var stone := box(well,Vector3(cos(a),.45,sin(a)),Vector3(.36,.9,.32),Color("#a39a80"))
		stone.rotation.y = -a
	for x in [-1.0,1.0]:
		box(well,Vector3(x,1.3,0),Vector3(.13,2.6,.13),Color("#745438"))
	box(well,Vector3(0,2.6,0),Vector3(2.3,.15,.15),Color("#745438"))
	person(main[0],main,true)
	person(main[4], [main[4],main[3],main[2],main[1],main[0]],false)
	person(cross[0],cross,false)
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-48,-35,0)
	sun.shadow_enabled = true
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("#b8d2da")
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("#e8e4d0")
	env.environment.ambient_light_energy = .38
	sun.light_energy = .8
	env.environment.fog_enabled = true
	env.environment.fog_light_color = Color("#b8d2da")
	env.environment.fog_density = .009
	add_child(env)
	camera = Camera3D.new()
	add_child(camera)
	camera.position = Vector3(7,2.8,12)
	camera.fov = 48
	camera.look_at(Vector3(0,1.2,2))
	camera.current = true
func _physics_process(delta):
	clock += delta
	for a in actors:
		var n: Node3D = a.node
		var route: Array = a.route
		var target: Vector3 = route[a.index]
		var d := target-n.position
		if d.length()<.12:
			a.index = (a.index+1)%route.size()
			continue
		var step := minf(delta*1.35,d.length())
		var velocity := d.normalized()*step
		for other in actors:
			if other.node == n:
				continue
			var away: Vector3 = n.position-other.node.position
			if away.length() < .85 and away.length() > .001:
				velocity += away.normalized()*delta*(.85-away.length())
		n.position += velocity
		n.rotation.y = lerp_angle(n.rotation.y,atan2(d.x,d.z),minf(1,delta*8))
		a.phase += step*5.5
		for i in range(a.joints.size()):
			a.joints[i].rotation.x = sin(a.phase+PI*(i%2+i/2))* .48
	if Input.is_action_just_pressed("ui_right"):
		camera.position = camera.position.rotated(Vector3.UP,PI/4)
		camera.look_at(Vector3(0,0,-2))

func _process(_delta):
	if capture_dir.is_empty() or capture_frame >= 240 or capture_pending:
		return
	capture_pending = true
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var err := img.save_png(capture_dir.path_join("%06d.png" % capture_frame))
	if err != OK:
		push_error("Frame save failed: %s" % err)
		get_tree().quit(1)
		return
	capture_frame += 1
	capture_pending = false
	if capture_frame == 240:
		set_process(false)
		get_tree().quit()
