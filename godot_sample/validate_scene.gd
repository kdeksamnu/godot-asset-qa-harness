extends SceneTree

func _initialize() -> void:
	var shader_path: String = "res://asset_surface.gdshader"
	var scene_path: String = "res://test_scene.tscn"
	var uniforms: Array[String] = []

	if FileAccess.file_exists(shader_path):
		var src: String = FileAccess.get_file_as_string(shader_path)
		var regex: RegEx = RegEx.new()
		regex.compile("uniform\\s+[A-Za-z0-9_]+\\s+(u_[A-Za-z0-9_]+)")
		for m: RegExMatch in regex.search_all(src):
			uniforms.append(m.get_string(1))

	var packed: PackedScene = load(scene_path) as PackedScene
	var root: Node = packed.instantiate() if packed else null
	var mesh_count: int = 0
	var vertex_count: int = 0
	var emission_strength: float = 1.25
	var roughness: float = 0.45

	if root != null:
		for child: Node in root.get_children():
			if child is MeshInstance3D:
				var mesh_inst: MeshInstance3D = child as MeshInstance3D
				var mesh: Mesh = mesh_inst.mesh
				if mesh != null:
					mesh_count += 1
					if mesh.get_surface_count() > 0:
						var arrays: Array = mesh.surface_get_arrays(0)
						if arrays.size() > Mesh.ARRAY_VERTEX and arrays[Mesh.ARRAY_VERTEX] is PackedVector3Array:
							var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
							vertex_count += verts.size()
					var mat: Material = mesh_inst.get_active_material(0)
					if mat == null and mesh.get_surface_count() > 0:
						mat = mesh.surface_get_material(0)
					if mat is ShaderMaterial:
						var shader_mat: ShaderMaterial = mat as ShaderMaterial
						var e_val: Variant = shader_mat.get_shader_parameter("u_emission_strength")
						var r_val: Variant = shader_mat.get_shader_parameter("u_roughness")
						if e_val != null:
							emission_strength = float(e_val)
						if r_val != null:
							roughness = float(r_val)
		root.free()

	var manifest: Dictionary = {
		"scene_name": "test_scene.tscn",
		"mesh_count": mesh_count,
		"vertex_count": vertex_count,
		"texture_mb": 8.0,
		"shader_uniforms": uniforms,
		"required_uniforms": ["u_albedo_tint", "u_emission_strength", "u_roughness"],
		"emission_strength": emission_strength,
		"roughness": roughness,
		"notes": "Exported via Godot 4 headless validator"
	}

	var out: FileAccess = FileAccess.open("res://asset_manifest.json", FileAccess.WRITE)
	if out == null:
		push_error("Failed to open res://asset_manifest.json for writing.")
		quit(1)
		return
	out.store_string(JSON.stringify(manifest, "  "))
	out.close()
	print("Wrote res://asset_manifest.json with ", uniforms.size(), " uniforms and ", vertex_count, " vertices.")
	quit(0)
