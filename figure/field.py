"""A field of pendulums, one per pixel, all with the plant from pendulum.py but without friction.
They start at rest from a smooth pattern of angles. Only the pendulums inside the letters have
the controller from pendulum.py. The rest swing, with a weak viscous drag between neighbours. Without
that drag neighbours drift out of phase and the picture turns into grain within half a minute."""
import numpy as np
from pendulum import G, M, m, l, F_MAX, K_E, A_PUMP, K_X, K_V, A_CART, dlqr, wrap

H, SUB = 0.005, 2                      # integration step [s], steps per controller period (10 ms)
K = dlqr()
DRAG = 1.6e-5                           # between neighbours, in picture heights squared per second


def deriv(v, th, w, F, d):
    sn, cs = np.sin(th), np.cos(th)
    a11, a12, a22 = M + m, m * l * cs, m * l * l
    r1, r2 = F + m * l * w * w * sn + d, m * G * l * sn + d * l * cs
    det = a11 * a22 - a12 * a12
    return (a22 * r1 - a12 * r2) / det, (a11 * r2 - a12 * r1) / det


class Field:
    def __init__(self, angle, controlled):
        self.th = angle.astype(np.float32)
        self.x, self.v, self.w = (np.zeros_like(self.th) for _ in range(3))
        self.on = controlled.astype(bool)
        self.bal = np.zeros_like(self.on)
        free = ~self.on
        self.across, self.down = free[:, 1:] & free[:, :-1], free[1:] & free[:-1]
        self.drag = np.float32(DRAG * angle.shape[0] ** 2 * H * SUB)

    def force(self):
        x, v, w, e = self.x, self.v, self.w, wrap(self.th)
        sn, cs = np.sin(e), np.cos(e)
        self.bal = np.where(self.bal, np.abs(e) <= 0.9, (np.abs(e) < 0.45) & (np.abs(w) < 5.0)) & self.on
        energy = 0.5 * m * l * l * w * w + m * G * l * (cs - 1.0)
        a = np.clip(K_E * energy / (m * G * l) * w * cs, -A_PUMP, A_PUMP) - np.clip(K_X * x + K_V * v, -A_CART, A_CART)
        swing = (M + m) * a + m * cs * (G * sn - a * cs) - m * l * w * w * sn
        hold = -(K[0] * x + K[1] * v + K[2] * e + K[3] * w)
        return np.where(self.on, np.clip(np.where(self.bal, hold, swing), -F_MAX, F_MAX), 0.0).astype(np.float32)

    def period(self, push=0.0):
        F = self.force()
        for _ in range(SUB):
            v, th, w = self.v, self.th, self.w
            a1, b1 = deriv(v, th, w, F, push)
            a2, b2 = deriv(v + H/2*a1, th + H/2*w, w + H/2*b1, F, push)
            a3, b3 = deriv(v + H/2*a2, th + H/2*(w + H/2*b1), w + H/2*b2, F, push)
            a4, b4 = deriv(v + H*a3, th + H*(w + H/2*b2), w + H*b3, F, push)
            self.x = self.x + H*v + H*H/6*(a1 + a2 + a3)
            self.th = th + H*w + H*H/6*(b1 + b2 + b3)
            self.v = v + H/6*(a1 + 2*a2 + 2*a3 + a4)
            self.w = w + H/6*(b1 + 2*b2 + 2*b3 + b4)
        dx, dy = np.diff(self.w, axis=1) * self.across * self.drag, np.diff(self.w, axis=0) * self.down * self.drag
        self.w[:, :-1] += dx; self.w[:, 1:] -= dx; self.w[:-1] += dy; self.w[1:] -= dy


# colour by angle: upright is near white, hanging is near black, the two sides differ in hue
STOPS = np.array([-180, -120, -70, -28, 0, 28, 70, 120, 180], float)
RGB = np.array([[8, 12, 24], [120, 38, 14], [232, 96, 40], [255, 214, 186], [250, 252, 255],
                [190, 220, 255], [56, 132, 236], [12, 48, 128], [8, 12, 24]], float)


def colour(th):
    d = np.degrees(wrap(th))
    return np.stack([np.interp(d, STOPS, RGB[:, i]) for i in range(3)], -1).astype(np.uint8)


def pattern(w, h):
    """Initial angles, 25 to 165 degrees away from upright on alternating sides."""
    u, y = np.meshgrid((np.arange(w) + .5) / h, (np.arange(h) + .5) / h)
    s = (np.sin(2.1*u + 1.3*np.sin(2.2*y + 0.6)) + 0.8*np.sin(3.4*y - 1.7*u + 0.9) + 0.6*np.sin(4.3*u + 2.6*y + 2.0)) / 2.4
    return np.pi - np.radians(150) * s
