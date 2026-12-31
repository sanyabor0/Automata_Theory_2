"""Abstract transfer functions specialised to the control flow of procedure.py."""
from math import inf

# Sign domain: a subset of {negative, zero, positive}.
NEG, ZERO, POS = frozenset({-1}), frozenset({0}), frozenset({1})
TOP = NEG | ZERO | POS
NONNEG = ZERO | POS
NONPOS = NEG | ZERO


def abstract_add(a, b):
    out = set()
    for x in a:
        for y in b:
            if x * y < 0:
                out.update(TOP)
            else:
                out.add((x + y > 0) - (x + y < 0))
    return frozenset(out)


def abstract_neg(a):
    return frozenset(-x for x in a)


def abstract_sub(a, b):
    return abstract_add(a, abstract_neg(b))


def abstract_mul(a, b):
    return frozenset(x * y for x in a for y in b)


def signs():
    # The two branches of n < 0 and the clamp at 8.
    n = TOP
    amount = abstract_neg(n & NEG) | (n & NONNEG)
    amount = POS | amount  # true: 8; false: amount in {0,+}
    entry = dict(n=n, amount=amount, step=POS, total=ZERO,
                 debt=NEG, i=POS)
    header = entry.copy()
    trace = [(0, header.copy())]
    iteration = 0
    while True:
        iteration += 1
        body = header.copy()
        body["i"] &= POS
        body["total"] = abstract_add(body["total"], body["step"])
        body["debt"] = abstract_sub(body["debt"], POS)
        body["i"] = abstract_sub(body["i"], POS)
        new_header = {k: entry[k] | body[k] for k in entry}
        trace.append((iteration, new_header.copy()))
        if new_header == header:
            break
        header = new_header
    end = header.copy()
    end["i"] &= NONPOS
    end["reserve"] = abstract_sub(end["total"], end["amount"])
    end["fee"] = abstract_add(POS, end["amount"])
    end["adjustment"] = abstract_mul(end["debt"], end["fee"])
    end["result"] = abstract_sub(
        abstract_add(end["reserve"], end["adjustment"]), POS)
    return end, trace


# Interval domain: (lower bound, upper bound); endpoints may be infinite.
def interval_join(a, b):
    return min(a[0], b[0]), max(a[1], b[1])


def interval_meet(a, b):
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi) if lo <= hi else None


def interval_add(a, b):
    return a[0] + b[0], a[1] + b[1]


def interval_neg(a):
    return -a[1], -a[0]


def interval_sub(a, b):
    return interval_add(a, interval_neg(b))


def interval_mul(a, b):
    # Operands of the multiplication in this procedure are finite.
    products = [x * y for x in a for y in b]
    return min(products), max(products)


def intervals():
    n = (-inf, inf)
    amount = interval_join(interval_neg(interval_meet(n, (-inf, -1))),
                           interval_meet(n, (0, inf)))
    # amount > 8: assign [8,8]; otherwise intersect with (-inf,8].
    amount = interval_join((8, 8), interval_meet(amount, (-inf, 8)))
    state = dict(n=n, amount=amount, step=(2, 2), total=(0, 0),
                 debt=(-3, -3), i=(4, 4))
    trace = [(0, state.copy())]
    # Iteration-sensitive analysis: split the guard, keep the exact counter.
    # No concrete input n is chosen. Every state represents all integer n.
    while True:
        exit_i = interval_meet(state["i"], (-inf, 0))
        body_i = interval_meet(state["i"], (1, inf))
        if body_i is None:
            assert exit_i is not None
            state["i"] = exit_i
            break
        assert exit_i is None  # provable from the singleton counter
        state["i"] = body_i
        state["total"] = interval_add(state["total"], state["step"])
        state["debt"] = interval_sub(state["debt"], (1, 1))
        state["i"] = interval_sub(state["i"], (1, 1))
        trace.append((len(trace), state.copy()))
    end = state.copy()
    end["reserve"] = interval_sub(end["total"], end["amount"])
    end["fee"] = interval_add((1, 1), end["amount"])
    end["adjustment"] = interval_mul(end["debt"], end["fee"])
    end["result"] = interval_sub(
        interval_add(end["reserve"], end["adjustment"]), (2, 2))
    return end, trace


def sign_text(a):
    return "{" + ",".join({-1: "-", 0: "0", 1: "+"}[x] for x in sorted(a)) + "}"


def interval_text(a):
    return f"[{a[0]},{a[1]}]"


if __name__ == "__main__":
    s, st = signs()
    v, vt = intervals()
    print("SIGN FIXPOINT")
    for k, state in st:
        print(f"H{k}: " + " ".join(f"{x}={sign_text(state[x])}" for x in ("total", "debt", "i")))
    print("\nINTERVAL LOOP")
    for k, state in vt:
        print(f"I{k}: " + " ".join(f"{x}={interval_text(state[x])}" for x in ("total", "debt", "i")))
    print("\nFINAL ANALYSIS")
    for key in s:
        print(f"{key:12s} {sign_text(s[key]):8s} {interval_text(v[key])}")
