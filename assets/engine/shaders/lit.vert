#version 330 core
// Default mesh shader: vertex stage. Optional PS1-style vertex snapping (u_snap = internal resolution, 0 = off).
uniform mat4 u_model;
uniform mat4 u_view_proj;
uniform mat3 u_normal_mat;
uniform vec2 u_snap;

in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;
in vec4 in_color;

out vec3 v_world;
out vec3 v_normal;
out vec2 v_uv;
noperspective out vec2 v_uv_affine;
out vec4 v_color;

void main() {
    vec4 world = u_model * vec4(in_position, 1.0);
    vec4 clip = u_view_proj * world;
    if (u_snap.x > 0.0 && clip.w > 0.0) {
        vec2 ndc = clip.xy / clip.w;
        vec2 pixel = floor((ndc * 0.5 + 0.5) * u_snap + 0.5);
        clip.xy = ((pixel / u_snap) - 0.5) * 2.0 * clip.w;
    }
    gl_Position = clip;
    v_world = world.xyz;
    v_normal = u_normal_mat * in_normal;
    v_uv = in_uv;
    v_uv_affine = in_uv;
    v_color = in_color;
}
