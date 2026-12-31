"""Variant 3: f(x, y) = x(y + 1), via primitive-recursive functions."""
import sys


# Initial functions on natural numbers (including zero).
def zero(*args):
    return 0


def succ(n):
    return n + 1


def projection(i):
    # Zero-based index of the selected argument.
    return lambda *args: args[i]


# Closure operators.
def compose(f, *inner):
    return lambda *args: f(*(g(*args) for g in inner))


def primitive_recursion(g, h):
    """R(g,h)(xs, 0) = g(xs); R(g,h)(xs,k+1) = h(xs,k,R(g,h)(xs,k))."""
    def rec(*args):
        *xs, n = args
        value = g(*xs)
        for k in range(n):
            value = h(*xs, k, value)
        return value
    return rec


Z, S, P, C, R = zero, succ, projection, compose, primitive_recursion
ONE = C(S, Z)
PRED = R(Z, P(0))
POS = R(Z, ONE)
NOT = R(ONE, Z)
ADD = R(P(0), C(S, P(2)))
MUL = R(Z, C(ADD, P(2), P(0)))

# CHOOSE(a,b,0)=a; CHOOSE(a,b,s+1)=b.
CHOOSE = R(P(0), P(1))
XOR = C(CHOOSE, P(0), C(NOT, P(0)), P(1))

# Input of these functions: magnitude of y, sign bit of y.
NEXT_MAG = C(CHOOSE, C(S, P(0)), C(PRED, P(0)), P(1))
NEXT_SIGN = C(CHOOSE, Z, C(POS, C(PRED, P(0))), P(1))

# Arguments in the order (mx, sx, my, sy).
MAG = C(MUL, P(0), C(NEXT_MAG, P(2), P(3)))
RAW_SIGN = C(XOR, P(1), C(NEXT_SIGN, P(2), P(3)))
# Arguments (result magnitude, raw sign). Canonicalize signed zero.
NORMAL_SIGN = C(CHOOSE, Z, P(1), C(POS, P(0)))


def f_encoded(mx, sx, my, sy):
    """Compute the magnitude and sign using only the constructions above."""
    magnitude = MAG(mx, sx, my, sy)
    sign = NORMAL_SIGN(magnitude, RAW_SIGN(mx, sx, my, sy))
    return magnitude, sign


# External representation only; not part of the mathematical core.
def encode(x):
    return abs(x), int(x < 0)


def decode(magnitude, sign):
    return -magnitude if sign else magnitude


def f(x, y):
    return decode(*f_encoded(*encode(x), *encode(y)))


EXAMPLES = (
    (0, 7), (1, 0), (3, 4), (7, 2),
    (-3, 4), (3, -4), (-3, -4),
    (8, -1), (-8, -1), (0, -7),
    (12, -2), (-12, 0), (25, 39), (-100, -11),
)


def main(args):
    if not args:
        pairs = EXAMPLES
    elif len(args) == 2:
        try:
            pairs = ((int(args[0]), int(args[1])),)
        except ValueError:
            print("Error: both arguments must be integers.", file=sys.stderr)
            return 2
    else:
        print("Usage: python3 recursion.py [x y]", file=sys.stderr)
        return 2
    for x, y in pairs:
        print(f"f({x}, {y}) = {f(x, y)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
