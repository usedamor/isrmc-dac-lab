"""Discretionary access control (DAC) model. Run: python3 dac.py VARIANT [SEED]"""
import random
import sys

# variant -> (number of subjects, number of objects), Appendix A
VARIANTS = dict(enumerate([
    (5, 5), (4, 4), (5, 4), (6, 5), (7, 6), (8, 3), (9, 4), (10, 4), (3, 5), (4, 6),
    (5, 3), (6, 4), (7, 4), (8, 5), (9, 6), (10, 3), (3, 4), (4, 4), (5, 5), (6, 6),
    (7, 3), (8, 4), (9, 4), (10, 5), (3, 6), (4, 3), (5, 4), (6, 4), (6, 5), (8, 6)], 1))
USERS = ["Admin", "Ivanov", "Petrenko", "Akhmetov", "Serikov",
         "Omarov", "Kim", "Nurlanov", "Sadykov", "Abenov"]

# 3-bit permissions; the value is the bit number n (1..3)
BITS = {"delegate": 1, "write": 2, "read": 3}


def allowed(cell, right):
    """Bit n is set when floor(cell / 2^(n-1)) is odd."""
    return (cell // 2 ** (BITS[right] - 1)) % 2 == 1


def describe(cell):
    if cell == 7:
        return "Full Access"
    if cell == 0:
        return "Deny"
    names = [("read", "Read"), ("write", "Write"), ("delegate", "Delegate Rights")]
    return ", ".join(label for right, label in names if allowed(cell, right))


def build_matrix(subjects, objects, rng):
    """Row 0 is the administrator (full access); other rows are random."""
    return [[7] * objects] + [[rng.randint(0, 7) for _ in range(objects)]
                              for _ in range(subjects - 1)]


def print_matrix(users, matrix):
    head = ["Subject / Object"] + [f"Object{j + 1}" for j in range(len(matrix[0]))]
    rows = [[u] + [describe(c) for c in row] for u, row in zip(users, matrix)]
    width = [max(len(r[i]) for r in [head] + rows) for i in range(len(head))]
    for r in [head] + rows:
        print(" | ".join(c.ljust(w) for c, w in zip(r, width)))


def ask_object(prompt, count):
    text = input(prompt).strip()
    if text.isdigit() and 1 <= int(text) <= count:
        return int(text) - 1
    print(f"No such object. Choose a number from 1 to {count}.")
    return None


def grant(users, matrix, giver):
    obj = ask_object("For which object is the right being granted? ", len(matrix[0]))
    if obj is None:
        return
    right = input("Which right is being granted? ").strip().lower()
    right = "delegate" if right == "delegate rights" else right
    if right not in BITS:
        print("Unknown right. Use read, write or delegate.")
        return
    name = input("To which user is the right being granted? ").strip()
    if name not in users:
        print("Operation denied. No such user.")
        return
    cell = matrix[giver][obj]
    # a subject needs the delegation right AND the right that is being passed on
    if not (allowed(cell, "delegate") and allowed(cell, right)):
        print("Operation denied. You do not have permission to perform this action.")
        return
    matrix[users.index(name)][obj] |= 2 ** (BITS[right] - 1)
    print("Operation succeeded.")


def session(users, matrix, me):
    print("Identification succeeded. Welcome to the system.")
    print("Your permissions:")
    for j, cell in enumerate(matrix[me]):
        print(f" Object{j + 1}: {describe(cell)}")
    while True:
        command = input("Awaiting your commands> ").strip().lower()
        if command == "quit":
            print(f"Session for user {users[me]} ended. Goodbye!")
            return
        if command in ("read", "write"):
            obj = ask_object("Which object is the operation performed on? ", len(matrix[0]))
            if obj is None:
                continue
            if allowed(matrix[me][obj], command):
                print("Operation succeeded.")
            else:
                print("Operation denied. You do not have permission to perform this action.")
        elif command == "grant":
            grant(users, matrix, me)
        else:
            print("Unknown command. Available: read, write, grant, quit.")


def main():
    if len(sys.argv) < 2 or not sys.argv[1].isdigit() or int(sys.argv[1]) not in VARIANTS:
        sys.exit("Usage: python3 dac.py VARIANT(1-30) [SEED]")
    subjects, objects = VARIANTS[int(sys.argv[1])]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else None
    users = USERS[:subjects]
    matrix = build_matrix(subjects, objects, random.Random(seed))
    print("Access matrix:")
    print_matrix(users, matrix)
    print("(type 'exit' at the User prompt to stop the program)")
    try:
        while (name := input("User: ").strip()) != "exit":
            if name in users:
                session(users, matrix, users.index(name))
            else:
                print("Identification failed. Unknown user.")
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
