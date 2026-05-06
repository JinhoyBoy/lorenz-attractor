from manim import *
import numpy as np


SIGMA = 10.0
RHO = 28.0
BETA = 8.0 / 3.0


def lorenz(state):
    x, y, z = state
    return np.array([
        SIGMA * (y - x),
        x * (RHO - z) - y,
        x * y - BETA * z,
    ])


def rk4_step(state, dt):
    k1 = lorenz(state)
    k2 = lorenz(state + 0.5 * dt * k1)
    k3 = lorenz(state + 0.5 * dt * k2)
    k4 = lorenz(state + dt * k3)
    return state + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)


def integrate(initial, dt=0.01, n_steps=3000):
    pts = np.zeros((n_steps + 1, 3))
    pts[0] = initial
    state = np.array(initial, dtype=float)
    for i in range(n_steps):
        state = rk4_step(state, dt)
        pts[i + 1] = state
    return pts


class LorenzAttractor(ThreeDScene):
    def construct(self):
        ic_red = np.array([1.0, 1.0, 1.0])
        ic_blue = np.array([1.0, 1.0, 1.0 + 1e-3])

        pts_red = integrate(ic_red)
        pts_blue = integrate(ic_blue)

        # Center and scale the attractor to fit nicely in the frame.
        scale = 0.12
        z_center = 25.0
        for arr in (pts_red, pts_blue):
            arr[:, 2] -= z_center
            arr *= scale

        self.set_camera_orientation(phi=70 * DEGREES, theta=-50 * DEGREES, zoom=0.9)

        n = len(pts_red)
        progress = ValueTracker(0.0)

        def curve_updater(pts, color):
            def _update(mob):
                idx = max(2, int(progress.get_value() * (n - 1)))
                new_curve = VMobject(color=color, stroke_width=1.8)
                new_curve.set_points_as_corners(pts[:idx])
                mob.become(new_curve)
            return _update

        def dot_updater(pts):
            def _update(mob):
                idx = max(1, int(progress.get_value() * (n - 1)))
                mob.move_to(pts[idx])
            return _update

        red_curve = VMobject(color=RED, stroke_width=1.8)
        red_curve.set_points_as_corners(pts_red[:2])
        red_curve.add_updater(curve_updater(pts_red, RED))

        blue_curve = VMobject(color=BLUE, stroke_width=1.8)
        blue_curve.set_points_as_corners(pts_blue[:2])
        blue_curve.add_updater(curve_updater(pts_blue, BLUE))

        red_dot = Dot3D(point=pts_red[0], color=RED, radius=0)
        blue_dot = Dot3D(point=pts_blue[0], color=BLUE, radius=0)
        red_dot.add_updater(dot_updater(pts_red))
        blue_dot.add_updater(dot_updater(pts_blue))

        self.add(red_curve, blue_curve, red_dot, blue_dot)

        #self.begin_ambient_camera_rotation(rate=0.08)
        self.play(progress.animate.set_value(1.0), run_time=40, rate_func=linear)
        #self.stop_ambient_camera_rotation()

        for mob in (red_curve, blue_curve, red_dot, blue_dot):
            mob.clear_updaters()

        self.wait(2)


if __name__ == "__main__":
    import subprocess
    subprocess.run(["manim", "-pqm", __file__, "LorenzAttractor"])
