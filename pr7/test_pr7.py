"""Independent numeric oracle and soundness checks; arithmetic outside the core."""
from itertools import product
from recursion import f, f_encoded, encode, EXAMPLES
from procedure import process
from abstract_analysis import signs, intervals


def test():
    checked = 0
    pairs = list(product(range(-30, 31), repeat=2)) + list(EXAMPLES)
    for x, y in pairs:
        expected = x * (y + 1)
        actual = f(x, y)
        assert actual == expected, (x, y, actual, expected)
        assert f_encoded(*encode(x), *encode(y)) == encode(expected)
        checked += 1
    s, st = signs()
    iv, it = intervals()
    assert len(st) == 3   # H0, H1, H2=H1
    assert len(it) == 5   # initial and four abstract loop steps
    assert iv["result"] == (-65, -1)
    for n in range(-1000, 1001):
        for name, value in process(n).items():
            sign = (value > 0) - (value < 0)
            assert sign in s[name], (n, name, value, s[name])
            assert iv[name][0] <= value <= iv[name][1], (n, name, value, iv[name])
    print(f"Recursive calculator: {checked} test pairs passed, including canonical sign.")
    print("Abstract signs and intervals: 2001 concrete procedure executions passed.")
    print("Inferred result interval: [-65, -1]; result is always negative.")


if __name__ == "__main__":
    test()
