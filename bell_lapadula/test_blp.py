import random
import blp

assert len(blp.VARIANTS) == 30 and blp.VARIANTS[20] == (6, 6)
assert blp.parse_level("top_secret") == 3 and blp.parse_level("1") == 1 and blp.parse_level("x") is None

# Example 1 / Example 2 of the guideline: FDD, CD-ROM, FILE1.DAT, FILE2.TXT, FILE3.TXT
m = blp.Model(4, 5, random.Random(0))
m.users = ["Administrator", "User1", "User2", "Guest"]
m.objects = [0, 1, 2, 2, 3]
m.maximum = [3, 2, 1, 0]
m.current = list(m.maximum)
reads = [[o for o in range(5) if m.can_read(s, o)] for s in range(4)]
writes = [[o for o in range(5) if m.can_write(s, o)] for s in range(4)]
assert reads == [[0, 1, 2, 3, 4], [0, 1, 2, 3], [0, 1], [0]]
assert writes == [[4], [2, 3, 4], [1, 2, 3, 4], [0, 1, 2, 3, 4]]

# change never exceeds the initial clearance, and can be restored
assert not m.change(2, 2)
assert m.change(1, 1) and m.current[1] == 1 and m.change(1, 2) and m.current[1] == 2

# System Z: read at SECRET, lower to NONCONFIDENTIAL, write down; each step is allowed
assert m.can_read(1, 2)
assert not m.can_write(1, 0)
assert m.change(1, 0) and m.can_write(1, 0)

# random model: administrator always has the maximum clearance
for seed in range(50):
    r = blp.Model(6, 6, random.Random(seed))
    assert r.maximum[0] == 3 and len(r.users) == 6 and len(r.objects) == 6
print("ALL TESTS PASSED")
