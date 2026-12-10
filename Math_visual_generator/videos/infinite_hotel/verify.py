"""Checks every claim the narration makes (Hilbert's hotel + Cantor's diagonal). Prints PASS/FAIL."""
import itertools
import random

ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


N = 10_000  # a finite window of the (infinite) hotel: room numbers 1..N
# n -> n+1: injective, every guest still has a room, room 1 is free
shift = {n: n + 1 for n in range(1, N)}
check("n->n+1 is one-to-one", len(set(shift.values())) == len(shift))
check("n->n+1 frees room 1 (and only room 1)", 1 not in shift.values() and all(r in shift.values() for r in range(2, N)))
# n -> n+k frees exactly rooms 1..k (ten, a thousand)
for k in (10, 1000):
    used = {n + k for n in range(1, N)}
    check(f"n->n+{k} frees exactly rooms 1..{k}", all(r not in used for r in range(1, k + 1)) and all(r in used for r in range(k + 1, N)))
# n -> 2n: one-to-one, every odd room free, even rooms all used; the odd rooms are infinitely many (one per guest)
dbl = {n: 2 * n for n in range(1, N)}
check("n->2n is one-to-one", len(set(dbl.values())) == len(dbl))
check("n->2n frees every odd room", all(r % 2 == 1 for r in range(1, 2 * N) if r not in dbl.values() and r < 2 * N - 1) )
check("odd rooms pair up with bus seats (seat s -> room 2s-1)", len({2 * s - 1 for s in range(1, N)}) == N - 1)
# examples said aloud: 1->2, 2->4, 3->6
check("1->2, 2->4, 3->6", (dbl[1], dbl[2], dbl[3]) == (2, 4, 6))
# Cantor: for ANY list of binary strings, the flipped diagonal differs from row k at digit k
random.seed(1)
for trial in range(200):
    L = 40
    rows = [[random.randint(0, 1) for _ in range(L)] for _ in range(L)]
    diag = [1 - rows[k][k] for k in range(L)]
    if not all(diag[k] != rows[k][k] for k in range(L)) or diag in rows:
        check("diagonal differs from every row", False)
        break
else:
    check("diagonal differs from every listed row (200 random lists)", True)
# even an exhaustive list of all strings of length L misses... nothing finite: the claim is about ENDLESS strings.
# Sanity: finite strings of length L can be listed (2^L of them), so the infinite length is essential.
L = 4
check("finite-length strings CAN all be listed (2^4 = 16)", len(set(itertools.product((0, 1), repeat=L))) == 16)
# v2 claims
check("room 100 -> 101 under n->n+1", shift[100] == 101)
used = {n + 1_000_000 for n in range(1, 2000)}
check("n->n+1,000,000 frees rooms 1..1,000,000 (spot check)", all(r not in used for r in (1, 999_999, 1_000_000)) and 1_000_001 in used)
# 'moving up infinitely far is not a room number': every room number is finite, so n+k with a fixed finite k is the only shift
# infinitely many buses: hotel guest n -> 2^n, bus b seat s -> p_b^s (p_b = (b+1)-th prime): one-to-one (unique factorisation)
def primes(k):
    out, c = [], 2
    while len(out) < k:
        if all(c % q for q in out if q * q <= c):
            out.append(c)
        c += 1
    return out
P = primes(8)
rooms = [2 ** n for n in range(1, 12)] + [P[b] ** sn for b in range(1, 8) for sn in range(1, 12)]
check("infinitely many buses: prime-power rooms never collide", len(rooms) == len(set(rooms)))
# reshuffle: the diagonal of ANY reordering also misses every row
random.seed(7)
rows = [[random.randint(0, 1) for _ in range(30)] for _ in range(30)]
for _ in range(50):
    random.shuffle(rows)
    dg = [1 - rows[k][k] for k in range(30)]
    if dg in rows:
        check("reshuffled list: diagonal still new", False); break
else:
    check("reshuffled lists (50): the flipped diagonal is always a new name", True)
print("ALL PASS" if ok else "SOME FAILED")
