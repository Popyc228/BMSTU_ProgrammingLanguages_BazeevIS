from math import pi, atan


def taylor_y(x, eps=1e-4):
    if x <= 1:
        return None
    term = -1.0 / x
    total = term
    n = 0
    while abs(term) > eps and n < 10000:
        n += 1
        term *= -(2 * n - 1) / ((2 * n + 1) * x * x)
        total += term
    return pi / 2 + total


def arctg_x(x, b):
    return atan(x) + b
