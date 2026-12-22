shader_type spatial;

uniform vec4 u_albedo_tint : source_color = vec4(0.85, 0.85, 0.90, 1.0);
uniform float u_emission_strength : hint_range(0.0, 4.0) = 1.25;
uniform float u_roughness : hint_range(0.0, 1.0) = 0.45;

void fragment() {
	ALBEDO = u_albedo_tint.rgb;
	ROUGHNESS = u_roughness;
	EMISSION = u_albedo_tint.rgb * u_emission_strength * 0.15;
}
