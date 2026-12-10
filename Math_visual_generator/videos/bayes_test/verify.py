"""Check every number the bayes_test narration states. Prints PASS/FAIL per claim."""
ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


SENS, FPR = 0.99, 0.01  # "99% accurate": catches 99 of 100 sick, false alarm for 1 of 100 healthy


def town(n, prevalence):
    sick = n * prevalence
    healthy = n - sick
    tp, fp = sick * SENS, healthy * FPR
    return sick, healthy, tp, fp, tp / (tp + fp)


def post(prior):
    return prior * SENS / (prior * SENS + (1 - prior) * FPR)


# Act 1: town of 1,000, 1 in 1,000 sick
s, h, tp, fp, p = town(1000, 1 / 1000)
check("1,000 people, 1 sick", s == 1)
check("sick person caught (99%)", tp == 0.99)
check("about 10 false alarms among 999 healthy", round(fp) == 10, f"{fp:.2f}")
check("11 positives, 1 sick", round(tp + fp) == 11)
check("one in eleven = about 9%", round(100 / 11) == 9 and round(100 * p) == 9, f"exact {100 * p:.2f}%")
check("989 healthy told 'healthy'", round(h - fp) == 989, f"{h - fp:.2f}")
check("healthy outnumber sick ~1,000 to 1", round(h / s) == 999)
check("false alarms outnumber the sick", fp > tp)

# Contrast: a common illness, 1 in 10
s, h, tp, fp, p = town(1000, 1 / 10)
check("1 in 10 -> 100 sick, ~99 caught", s == 100 and round(tp) == 99)
check("~9 false alarms among 900", round(fp) == 9)
check("positive -> about 92% sick", round(100 * p) == 92, f"{100 * p:.2f}%")

# Act 2: town of 10,000, re-test the positives with an independent test of the same accuracy
s, h, tp, fp, p = town(10000, 1 / 1000)
check("10,000 people, 10 sick, ~10 caught", s == 10 and round(tp) == 10, f"{tp:.1f}")
check("about 100 false alarms", round(fp) == 100, f"{fp:.2f}")
check("about 110 positives, still ~9%", round(tp + fp) == 110 and round(100 * p) == 9)
tp2, fp2 = tp * SENS, fp * FPR
check("second test: ~10 sick caught again", round(tp2) == 10, f"{tp2:.2f}")
check("second test: ~1 false alarm out of ~100", round(fp2) == 1, f"{fp2:.2f}")
p2 = tp2 / (tp2 + fp2)
check("ten in eleven = about 91%", round(100 * 10 / 11) == 91 and round(100 * p2) == 91, f"exact {100 * p2:.2f}%")
check("Bayes form agrees: 9% prior -> 91%", round(100 * post(post(1 / 1000))) == 91)
check("1 in 11 prior is 'common', like 1 in 10", abs(1 / 11 - 1 / 10) < 0.01)

# Face scanner: 1 wanted person among 50,000 fans
check("scanner: ~500 false alarms in 50,000", round((50000 - 1) * FPR) == 500)

# History (from sources, not computable): Casscells, Schoenberger & Graboys (1978, NEJM): 60 people at
# Harvard Medical School hospitals; 11 gave the right answer. Bayes' essay published 1763.
check("Harvard 1978: 11 of 60 right = fewer than one in five", 11 / 60 < 0.2)
check("most doctors got it wrong: 49 of 60 wrong", 60 - 11 == 49 and 49 / 60 > 0.5)
check("Bayes 1763: over 250 years ago", 2026 - 1763 > 250)

print("ALL PASS" if ok else "SOME FAILED")
