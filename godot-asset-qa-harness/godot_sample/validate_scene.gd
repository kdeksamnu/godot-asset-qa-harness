extends SceneTree

func _initialize() -> void:
	var shader_path := "res://asset_surface.gdshader"
	var scene_path := "res://test_scene.tscn"
	var uniforms: Array[String] = []

	if FileAccess.file_exists(shader_path):
		var src := FileAccess.get_file_as_string(shader_path)
		var regex := RegEx.new()
		regex.compile("uniform\\s+[A-Za-z0-9_]+\\s+(u_[A-Za-z0-9_]+)")
		for m in regex.search_all(src):
			uniforms.append(m.get_string(1))

	var packed: PackedScene = load(scene_path)
	var root := packed.instantiate() if packed else null
	var mesh_count := 0
	var vertex_count := 0
	var emission_strength := 1.25
	var roughness := 0.45

	if root:
		for child in root.get_children():
			if child is MeshInstance3D and child.mesh:
				mesh_count += 1
				var arrays := child.mesh.get_mesh_arrays()
				if arrays.size() > Mesh.ARRAY_VERTEX and arrays[Mesh.ARRAY_VERTEX] is PackedVector3Array:
					vertex_count += arrays[Mesh.ARRAY_VERTEX].size()
				var mat := child.mesh.surface_get_material(0)
				if mat is ShaderMaterial:
					var e_val = mat.get_shader_parameter("u_emission_strength")
					var r_val = mat.get_shader_parameter("u_roughness")
					if e_val != null:
						emission_strength = float(e_val)
					if r_val != null:
						roughness = float(r_val)
		root.free()

	var manifest := {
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

	var out := FileAccess.open("res://asset_manifest.json", FileAccess.WRITE)
	out.store_string(JSON.stringify(manifest, "  "))
	out.close()
	print("Wrote res://asset_manifest.json with ", uniforms.size(), " uniforms.")
	quit(0)
