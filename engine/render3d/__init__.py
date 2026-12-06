"""3D module of PyKaizersEngine (active when configs.game.render_mode == "3d").

Importing this package is cheap and needs only numpy. The OpenGL renderer lives in
`engine.render3d.renderer3d` and is imported by main.py only in 3D mode (it needs moderngl).
"""
