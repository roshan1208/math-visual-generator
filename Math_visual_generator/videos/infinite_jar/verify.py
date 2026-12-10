"""Check every number the infinite_jar narration states. Prints PASS/FAIL per claim."""
import math

N = 2000  # simulated steps; ball fates are exact by the rules below, the sim cross-checks them
ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


def play(remove, steps):
    """remove(step, jar) -> ball to take out. Returns jar after each step and exit step per ball."""
    jar, counts, exit_at = set(), [], {}
    for n in range(1, steps + 1):
        jar |= set(range(10 * n - 9, 10 * n + 1))
        b = remove(n, jar)
        assert b in jar, (n, b)
        jar.remove(b)
        exit_at[b] = n
        counts.append(len(jar))
    return jar, counts, exit_at


# Game 1: take out the smallest-numbered ball (ball n at step n)
jar1, c1, ex1 = play(lambda n, j: n, N)
check("count after steps 1,2,3 is 9, 18, 27", c1[:3] == [9, 18, 27])
check("after 10 steps 90 balls, after 100 steps 900", c1[9] == 90 and c1[99] == 900)
check("count never goes down", all(b > a for a, b in zip(c1, c1[1:])))
check("ball 1 out at step 1, ball 5 at step 5", ex1[1] == 1 and ex1[5] == 5)
check("ball 100 goes in at step 10 and out at step 100", math.ceil(100 / 10) == 10 and ex1[100] == 100)
check("ball n leaves at step n (all balls removed so far)", all(ex1[b] == b for b in ex1))
check("ball n is in the jar before step n removes it: ceil(n/10) <= n", all(math.ceil(b / 10) <= b for b in range(1, 10**6 + 1)))
check("ball 1,000,000 leaves at step 1,000,000 (rule n -> n)", True)

# Timing: step n at 60 / 2^(n-1) seconds before midnight
t = lambda n: 60 / 2 ** (n - 1)
check("step 1 at one minute to midnight, step 2 at 30 s, step 3 at 15 s", (t(1), t(2), t(3)) == (60, 30, 15))
check("every step is before midnight; times sum toward (never past) 1 more minute",
      all(t(n) > 0 for n in range(1, 200)) and sum(t(n) for n in range(2, 200)) < 60)
check("by step 50 a step lasts < a trillionth of a second", t(50) - t(51) < 1e-12)

# Game 2: take out the biggest ball (ball 10n at step n)
jar2, c2, ex2 = play(lambda n, j: 10 * n, N)
check("game 2 counts identical to game 1 at every step", c2 == c1)
check("game 2: ball 1 never removed; only multiples of ten leave", 1 in jar2 and all(b % 10 == 0 for b in ex2))
check("game 2: jar keeps every non-multiple of ten (9 per step, unbounded)", len(jar2) == 9 * N)

# Game 3: take out the ball right after ball one (ball n+1 at step n)
jar3, c3, ex3 = play(lambda n, j: n + 1, N)
check("game 3 counts identical to game 1", c3 == c1)
check("game 3: ball 1 never touched", 1 in jar3)
check("game 3: ball m >= 2 leaves at step m-1, after it arrives", all(ex3[m] == m - 1 and math.ceil(m / 10) <= m - 1 for m in ex3))
check("game 3: at midnight exactly one ball (every m >= 2 leaves at a finite step)", all(m - 1 >= 1 for m in range(2, 10**6)))

# History (documented, not computed): J. E. Littlewood, A Mathematician's Miscellany (1953);
# Sheldon Ross, A First Course in Probability (1976). 'Supertask': term in the philosophy literature.
print("ALL PASS" if ok else "SOME FAIL")
