#version 330 core
// Draws the 2D layer (HUD / console) over the 3D image.
uniform sampler2D u_tex;
in vec2 v_uv;
out vec4 frag_color;
void main() { frag_color = texture(u_tex, v_uv); }
