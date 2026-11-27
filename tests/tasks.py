#!/usr/bin/env python3
"""tasks.py: five hard tasks with answers computed here (the categories and limits of the 2026-11-24 Q8 test 053,
whose prompts were lost with ~/Inkling2-P100).  `python3 tasks.py` prints the tasks and checks the answers."""
import itertools, math
from fractions import Fraction

END = "\n\nThink it through, then end your reply with one line of the form 'ANSWER: <value>'."

def t1():   # permutations: no two consecutive integers adjacent, n = 7
    n = sum(1 for p in itertools.permutations(range(1, 8)) if all(abs(p[i] - p[i + 1]) != 1 for i in range(6)))
    q = ("How many permutations (p1, ..., p7) of the numbers 1, 2, ..., 7 have no two consecutive integers next to "
         "each other, that is |p_i - p_(i+1)| != 1 for every i from 1 to 6?" + END)
    return q, str(n)

# knights (always true) and knaves (always lie); the statements are checked for a unique solution
KN = [("A", "C and I are not both knights."),
      ("B", "Exactly one of A and E is a knight."),
      ("C", "Exactly one of D and me is a knight."),
      ("D", "Exactly four of us five are knights."),
      ("E", "Exactly one of D and A is a knight.")]
def kn_truth(w):
    A, B, C, D, E = w
    return [not (C and A), A != E, D != C, sum(w) == 4, D != A]
def t2():
    sols = [w for w in itertools.product([True, False], repeat=5) if all(s == k for s, k in zip(kn_truth(w), w))]
    assert len(sols) == 1, sols
    ans = ",".join(n for (n, _), k in zip(KN, sols[0]) if k)
    q = ("On an island every inhabitant is a knight, who always tells the truth, or a knave, who always lies. "
         "Five inhabitants A, B, C, D and E say:\n" + "\n".join(f"{n}: \"{s}\"" for n, s in KN) +
         "\nWhich of them are knights? Give the letters of all the knights, separated by commas." + END)
    return q, ans

def t3():   # code: subarrays with sum divisible by k, checked by 12 tests
    def ref(nums, k):
        return sum(1 for i in range(len(nums)) for j in range(i, len(nums)) if sum(nums[i:j + 1]) % k == 0)
    cases = [([4, 5, 0, -2, -3, 1], 5), ([5], 9), ([1, 2, 3], 3), ([0, 0, 0], 1), ([-1, 2, 9], 2), ([7, -7, 7], 7),
             ([2, -2, 2, -4], 6), ([1] * 10, 3), ([10, -10, 10, -10, 10], 5), ([3, 1, 4, 1, 5, 9, 2, 6], 4),
             ([-5, -5, -5], 5), ([1, 3, 5, 7, 9, 11, 13], 8)]
    tests = [(c, ref(*c)) for c in cases]
    q = ("Write a Python function solve(nums: list[int], k: int) -> int that returns the number of non-empty "
         "contiguous subarrays of nums whose sum is divisible by k (k >= 1; nums may contain negative numbers and "
         "zeros). It must run in O(len(nums)) time. Give the complete function in one ```python code block.")
    return q, tests

def t4():   # number theory
    n = pow(3, 2026, 1000)
    q = "What is the remainder when 3^2026 is divided by 1000?" + END
    return q, str(n)

def t5():   # dice
    v = sum(1 for r in itertools.product(range(1, 7), repeat=8) if len(set(r)) == 6)
    f = Fraction(v, 6 ** 8)
    q = ("Eight fair six-sided dice are rolled. What is the probability that each of the six faces appears at least "
         "once? Give the answer as a fraction in lowest terms." + END)
    return q, f"{f.numerator}/{f.denominator}"

TASKS = [("T1-permutations", t1), ("T2-knights", t2), ("T3-code", t3), ("T4-number-theory", t4), ("T5-dice", t5)]

if __name__ == "__main__":
    for name, f in TASKS:
        q, a = f()
        print(name, "->", a if not isinstance(a, list) else f"{len(a)} tests")
        print("   ", q[:160].replace("\n", " "))
