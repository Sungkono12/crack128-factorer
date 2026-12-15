"""Factor up to 128 integers < 2^62: deterministic Miller-Rabin for
64-bit inputs + Brent's Pollard rho with batched gcd."""
import os
import sys
from math import gcd

SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
# Deterministic Miller-Rabin bases for n < 2^64.
BASES = [2, 325, 9375, 28178, 450775, 9780504, 1795265022]


def is_prime(n):
    if n < 2:
        return False
    for p in SMALL:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in BASES:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y, r, q, g = 2, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(256, r - k)):
                    y = (y * y + c) % n
                    d = x - y
                    q = q * (d if d >= 0 else -d) % n
                g = gcd(q, n)
                k += 256
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1


def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    d = rho(n)
    factor(d, out)
    factor(n // d, out)


def solve(text):
    nums = list(map(int, text.split()))
    if not nums:
        return ""
    n, xs = nums[0], nums[1:1 + nums[0]]
    lines = []
    for x in xs:
        out = []
        for p in SMALL:
            while x % p == 0 and x > 1:
                out.append(p)
                x //= p
        if x > 1:
            factor(x, out)
        out.sort()
        lines.append(" ".join(map(str, out)))
    return "\n".join(lines) + ("\n" if lines else "")


if os.path.isdir("/input"):
    for f in os.listdir("/input"):
        if f.endswith(".in"):
            with open("/input/" + f) as fh:
                ans = solve(fh.read())
            with open("/output/" + f[:-3] + ".out", "w") as fh:
                fh.write(ans)
else:
    sys.stdout.write(solve(sys.stdin.read()))
