"""Procedure for abstract interpretation; Python integers do not overflow."""
import sys


def process(n):
    if n < 0:
        amount = -n
    else:
        amount = n
    if amount > 8:
        amount = 8
    step = 2
    total = 0
    debt = -3
    i = 4
    while i > 0:
        total = total + step
        debt = debt - 1
        i = i - 1
    reserve = total - amount
    fee = 1 + amount
    adjustment = debt * fee
    result = reserve + adjustment - 2
    return dict(n=n, amount=amount, step=step, total=total,
                debt=debt, i=i, reserve=reserve, fee=fee,
                adjustment=adjustment, result=result)


if __name__ == "__main__":
    for n in (list(map(int, sys.argv[1:])) or [-12, -3, 0, 4, 12]):
        print(" ".join(f"{key}={value}" for key, value in process(n).items()))
