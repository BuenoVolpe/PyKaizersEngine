#version 330 core
// Default mesh shader: texture * color * (ambient + sun + up to 4 point lights), then linear fog.
uniform sampler2D u_tex;
uniform int u_has_tex;
uniform vec4 u_color;
uniform vec2 u_uv_scale;
uniform vec2 u_uv_offset;
uniform int u_unlit;
uniform float u_alpha_cutoff;
uniform float u_affine;          // 1.0 = affine (PS1) texture mapping

uniform vec3 u_cam_pos;
uniform vec3 u_ambient;
uniform vec3 u_sun_dir;          // direction the light travels (normalized)
uniform vec3 u_sun_color;        // color * intensity
uniform int u_point_count;
uniform vec3 u_point_pos[4];
uniform vec3 u_point_color[4];   // color * intensity
uniform float u_point_range[4];

uniform int u_fog_on;
uniform vec3 u_fog_color;
uniform float u_fog_near;
uniform float u_fog_far;

in vec3 v_world;
in vec3 v_normal;
in vec2 v_uv;
noperspective in vec2 v_uv_affine;
in vec4 v_color;

out vec4 frag_color;

void main() {
    vec2 uv = mix(v_uv, v_uv_affine, u_affine) * u_uv_scale + u_uv_offset;
    vec4 base = u_color * v_color;
    if (u_has_tex == 1) base *= texture(u_tex, uv);
    if (base.a < u_alpha_cutoff) discard;

    vec3 rgb = base.rgb;
    if (u_unlit == 0) {
        vec3 n = normalize(v_normal);
        if (!gl_FrontFacing) n = -n;
        vec3 light = u_ambient + max(dot(n, -u_sun_dir), 0.0) * u_sun_color;
        for (int i = 0; i < u_point_count; i++) {
            vec3 d = u_point_pos[i] - v_world;
            float dist = length(d);
            float att = clamp(1.0 - dist / max(u_point_range[i], 0.001), 0.0, 1.0);
            light += max(dot(n, d / max(dist, 0.0001)), 0.0) * u_point_color[i] * att * att;
        }
        rgb *= light;
    }
    if (u_fog_on == 1) {
        float f = clamp((length(v_world - u_cam_pos) - u_fog_near) / max(u_fog_far - u_fog_near, 0.001), 0.0, 1.0);
        rgb = mix(rgb, u_fog_color, f);
    }
    frag_color = vec4(rgb, base.a);
}
