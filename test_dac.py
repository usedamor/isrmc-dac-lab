import builtins, random
import dac

assert [dac.describe(c) for c in (0, 3, 7)] == ["Deny", "Write, Delegate Rights", "Full Access"]
assert dac.allowed(3, "write") and not dac.allowed(3, "read")
m = dac.build_matrix(5, 5, random.Random(1))
assert m[0] == [7] * 5 and len(m) == 5 and len(dac.VARIANTS) == 30

def grant(cell, right):
    matrix, feed = [[cell], [0]], iter(["1", right, "B"])
    builtins.input = lambda _="": next(feed)
    dac.grant(["A", "B"], matrix, 0)
    return matrix[1][0]

assert grant(5, "read") == 4      # has read + delegate
assert grant(4, "read") == 0      # no delegation right
assert grant(5, "write") == 0     # cannot pass on a right not held
assert grant(7, "delegate") == 1
print("ALL TESTS PASSED")
