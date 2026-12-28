"""Cart-pole swing-up, balance and disturbance rejection.

Plant:      nonlinear cart-pole, RK4 at 1 ms
Controller: sampled at T = 10 ms, zero-order hold, saturated force
            1. energy pumping until the pole is close to upright
            2. discrete LQR about the upright equilibrium
            The full state is assumed measured, without noise or computing delay.
Disturbance: two pushes on the tip of the pole; after the second it falls and swings up again
"""
import numpy as np
from scipy.linalg import expm, solve_discrete_are

G = 9.81
M, m, l = 0.5, 0.2, 0.30          # cart [kg], bob [kg], pole length [m]
B_CART, B_PIVOT = 0.1, 0.0008     # viscous friction
F_MAX = 9.0                       # actuator limit [N]
T, H = 0.010, 0.001               # controller period, integration step [s]
T_END = 12.0
K_E, A_PUMP = 4.0, 6.0            # swing-up: energy gain, largest pumping acceleration [m/s^2]
K_X, K_V, A_CART = 6.0, 4.0, 8.0 # swing-up: cart position and speed gains, largest correction [m/s^2]
# pushes on the bob: start [s], length [s], force [N]; the second one is too hard to balance out
PUSHES = ((4.0, 0.05, 5.0), (6.6, 0.20, 8.0))


def deriv(s, F, d):
    """s = [x, v, th, w], th = 0 upright, positive clockwise. d = horizontal force on the bob."""
    x, v, th, w = s
    sn, cs = np.sin(th), np.cos(th)
    # (M+m) a + m l al cos - m l w^2 sin = F - b v + d
    # m l a cos + m l^2 al = m g l sin - c w + d l cos
    A = np.array([[M + m, m * l * cs], [m * l * cs, m * l * l]])
    r = np.array([F - B_CART * v + m * l * w * w * sn + d,
                  m * G * l * sn - B_PIVOT * w + d * l * cs])
    a, al = np.linalg.solve(A, r)
    return np.array([v, a, w, al])


def dlqr():
    f0 = np.zeros(4)
    eps = 1e-6
    A = np.column_stack([(deriv(e, 0, 0) - deriv(-e, 0, 0)) / (2 * eps) for e in np.eye(4) * eps])
    B = ((deriv(f0, eps, 0) - deriv(f0, -eps, 0)) / (2 * eps)).reshape(4, 1)
    Z = expm(np.block([[A, B], [np.zeros((1, 5))]]) * T)
    Ad, Bd = Z[:4, :4], Z[:4, 4:]
    Q, R = np.diag([6.0, 1.0, 12.0, 0.6]), np.array([[0.12]])
    P = solve_discrete_are(Ad, Bd, Q, R)
    return np.linalg.solve(R + Bd.T @ P @ Bd, Bd.T @ P @ Ad).ravel()


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def simulate():
    K = dlqr()
    s = np.array([0.0, 0.0, np.pi - 0.03, 0.0])
    n = int(round(T_END / H))
    every = int(round(T / H))
    out = np.zeros((n // every + 1, 6))
    F, mode, caught = 0.0, 0, None
    for i in range(n + 1):
        t = i * H
        if i % every == 0:
            x, v, th, w = s
            e = wrap(th)
            energy = 0.5 * m * l * l * w * w + m * G * l * (np.cos(th) - 1.0)
            if mode == 0 and abs(e) < 0.45 and abs(w) < 5.0:
                mode, caught = 1, t if caught is None else caught
            if mode == 1 and abs(e) > 0.9:
                mode = 0
            if mode == 0:
                # cart acceleration: feed the pole energy it lacks, keep the cart near the middle
                sn, cs = np.sin(th), np.cos(th)
                a = np.clip(K_E * energy / (m * G * l) * w * cs, -A_PUMP, A_PUMP)
                a -= np.clip(K_X * x + K_V * v, -A_CART, A_CART)
                # force that gives this acceleration, from the model
                F = (M + m) * a + m * cs * (G * sn - a * cs) - m * l * w * w * sn + B_CART * v
            else:
                F = -K @ np.array([x, v, e, w])
            F = float(np.clip(F, -F_MAX, F_MAX))
            out[i // every] = [t, x, th, w, F, mode]
        d = sum(f for start, length, f in PUSHES if start <= t < start + length)
        k1 = deriv(s, F, d); k2 = deriv(s + H / 2 * k1, F, d)
        k3 = deriv(s + H / 2 * k2, F, d); k4 = deriv(s + H * k3, F, d)
        s = s + H / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return out, K, caught


if __name__ == "__main__":
    run, gains, caught = simulate()
    angle = np.degrees(wrap(run[:, 2]))
    print("LQR gains", gains.round(2), " first catch", caught, "s")
    print("cart travel [m]", run[:, 1].min().round(2), run[:, 1].max().round(2))
    for t, x, a, F, mode in zip(run[::50, 0], run[::50, 1], angle[::50], run[::50, 4], run[::50, 5]):
        print(f"{t:5.1f} s  cart {x:+.2f} m  pole {a:+7.1f} deg  force {F:+5.2f} N  {'balance' if mode else 'swing-up'}")
