#version 330 core
// Final pass over the low-resolution 3D image: ordered dithering, color posterize, palette quantization.
uniform sampler2D u_scene;
uniform vec2 u_resolution;       // internal resolution
uniform float u_dither;          // 0 = off
uniform float u_levels;          // color levels per channel, <= 1 = off
uniform int u_palette_n;         // 0 = off
uniform vec3 u_palette[64];

in vec2 v_uv;
out vec4 frag_color;

const float BAYER[16] = float[16](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);

void main() {
    vec3 c = texture(u_scene, v_uv).rgb;
    ivec2 p = ivec2(floor(v_uv * u_resolution));
    if (u_dither > 0.0) c += (BAYER[(p.y & 3) * 4 + (p.x & 3)] / 16.0 - 0.5) * u_dither;
    if (u_levels > 1.0) c = floor(c * (u_levels - 1.0) + 0.5) / (u_levels - 1.0);
    if (u_palette_n > 0) {
        float best = 1e9;
        vec3 chosen = c;
        for (int i = 0; i < u_palette_n; i++) {
            vec3 d = c - u_palette[i];
            float dd = dot(d, d);
            if (dd < best) { best = dd; chosen = u_palette[i]; }
        }
        c = chosen;
    }
    frag_color = vec4(c, 1.0);
}
