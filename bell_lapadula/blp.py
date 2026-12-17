"""Bell-LaPadula mandatory access control model. Run: python3 blp.py VARIANT [SEED]"""
import random
import sys

# variant -> (number of subjects, number of objects), Appendix A of the guideline
VARIANTS = dict(enumerate([
    (4, 4), (4, 6), (5, 4), (6, 5), (7, 6), (8, 3), (9, 4), (10, 4), (4, 5), (4, 6),
    (5, 3), (6, 4), (7, 4), (8, 5), (9, 6), (10, 3), (4, 5), (4, 4), (5, 5), (6, 6),
    (7, 3), (8, 4), (9, 4), (10, 5), (3, 6), (4, 3), (5, 4), (6, 4), (6, 5), (8, 6)], 1))

# set A, encoded 0..3 from lowest to highest
LEVELS = ["NONCONFIDENTIAL", "CONFIDENTIAL", "SECRET", "TOP SECRET"]
ADMIN = "Administrator"


class Model:
    def __init__(self, subjects, objects, rng):
        self.users = [ADMIN] + [f"User{i}" for i in range(1, subjects)]
        # object classifications x(O_j)
        self.objects = [rng.randint(0, 3) for _ in range(objects)]
        # subject clearances x(S_i); the administrator always gets the maximum level
        self.maximum = [3] + [rng.randint(0, 3) for _ in range(subjects - 1)]
        # active (current) level, which 'change' can lower and restore
        self.current = list(self.maximum)

    def can_read(self, s, o):
        """Simple security property, No Read Up: x(O) <= x(S)."""
        return self.objects[o] <= self.current[s]

    def can_write(self, s, o):
        """*-property, No Write Down: x(O) >= x(S)."""
        return self.objects[o] >= self.current[s]

    def change(self, s, level):
        """A subject may set any active level up to its initial (maximum) clearance."""
        if level > self.maximum[s]:
            return False
        self.current[s] = level
        return True

    def show(self):
        print("OBJECTS:")
        for j, level in enumerate(self.objects, 1):
            print(f" Object {j}: {LEVELS[level]}")
        print("SUBJECTS:")
        for s, user in enumerate(self.users):
            note = "" if self.current[s] == self.maximum[s] else f" (maximum {LEVELS[self.maximum[s]]})"
            print(f" {user}: {LEVELS[self.current[s]]}{note}")


def parse_level(text):
    text = text.strip().upper().replace("_", " ")
    if text.isdigit() and int(text) < len(LEVELS):
        return int(text)
    return LEVELS.index(text) if text in LEVELS else None


def ask_object(model):
    text = input("At what object? ").strip()
    if text.isdigit() and 1 <= int(text) <= len(model.objects):
        return int(text) - 1
    print(f"No such object. Choose a number from 1 to {len(model.objects)}.")
    return None


def session(model, s):
    user = model.users[s]
    while True:
        command = input("Command> ").strip().lower()
        if command == "exit":
            print(f"{user} logged out.")
            return
        if command in ("read", "write"):
            o = ask_object(model)
            if o is None:
                continue
            check = model.can_read if command == "read" else model.can_write
            print(f"{command.capitalize()} {'success' if check(s, o) else 'denied'}")
        elif command == "change":
            level = parse_level(input("Enter CLASSIFICATION: "))
            if level is None:
                print("Unknown classification. Use " + ", ".join(LEVELS) + ".")
            elif model.change(s, level):
                print(f"{user} is {LEVELS[level]}")
            else:
                print(f"Change denied: the initial clearance of {user} is {LEVELS[model.maximum[s]]}")
        else:
            print("Unknown command. Available: read, write, change, exit.")


def main():
    if len(sys.argv) < 2 or not sys.argv[1].isdigit() or int(sys.argv[1]) not in VARIANTS:
        sys.exit("Usage: python3 blp.py VARIANT(1-30) [SEED]")
    subjects, objects = VARIANTS[int(sys.argv[1])]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else None
    model = Model(subjects, objects, random.Random(seed))
    print("(type 'quit' at the Login prompt to stop the program)")
    try:
        while True:
            model.show()
            name = input("Login: ").strip()
            while name not in model.users and name != "quit":
                print("Identification failed: unknown user.")
                name = input("Login: ").strip()
            if name == "quit":
                return
            session(model, model.users.index(name))
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
