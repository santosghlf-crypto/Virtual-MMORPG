shader_type canvas_item;
render_mode unshaded;
uniform sampler2D scene_depth : filter_nearest, repeat_disable;
uniform vec2 map_dimensions;
uniform vec4 sprite_rect;
uniform float foot_depth;
uniform float height_depth;
uniform float quantization = 100.0;
uniform bool use_occlusion = true;
void fragment() {
	vec4 tex = texture(TEXTURE, UV);
	vec2 pos = sprite_rect.xy + UV * sprite_rect.zw;
	if (use_occlusion && tex.a > 0.0 && all(greaterThanEqual(pos,vec2(0.0))) && all(lessThan(pos,map_dimensions))) {
		vec2 uv = (floor(pos) + vec2(0.5)) / map_dimensions;
		vec2 encoded = texture(scene_depth,uv).rg;
		float z = (round(encoded.r*255.0) + round(encoded.g*255.0)*256.0)/quantization;
		float pawn_depth = foot_depth + (1.0-UV.y)*height_depth;
		if (z+0.09 < pawn_depth) discard;
	}
	COLOR = tex;
}
