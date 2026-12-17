"""Picks a matrix that can show every case of the demo and builds the input for each part of it."""
import random
import dac

VARIANT, SEED = 7, None   # SEED None: first usable seed from VARIANT upwards


def usable(variant, seed):
    """Returns (matrix, u, j, v) when user u can read and delegate on object j, user v cannot read j,
    and u is refused a write somewhere; otherwise None."""
    subjects, objects = dac.VARIANTS[variant]
    m = dac.build_matrix(subjects, objects, random.Random(seed))
    for u in range(1, subjects):
        if not any(not dac.allowed(c, "write") for c in m[u]):
            continue
        for j in range(objects):
            if m[u][j] & 5 != 5:
                continue
            for v in range(1, subjects):
                if v != u and not dac.allowed(m[v][j], "read"):
                    return m, u, j, v
    return None


def plan(variant=VARIANT, seed=SEED):
    if seed is None:
        seed = next(s for s in range(variant, variant + 1000) if usable(variant, s))
    m, u, j, v = usable(variant, seed)
    users = dac.USERS[:dac.VARIANTS[variant][0]]
    denied = next(k for k, c in enumerate(m[u]) if not dac.allowed(c, "write"))
    o, d = str(j + 1), str(denied + 1)
    steps = [["Stranger", users[v], "read", o, "quit"],
             [users[u], "read", o, "write", d, "grant", o, "read", users[v], "quit"],
             [users[v], "read", o, "grant", o, "read", "Admin", "quit"]]
    return dict(seed=seed, matrix=m, users=users, u=u, j=j, v=v, denied=denied, steps=steps,
                v_delegates=dac.allowed(m[v][j], "delegate"))


if __name__ == "__main__":
    p = plan()
    print(p["seed"], p["users"][p["u"]], p["users"][p["v"]], "object", p["j"] + 1, "denied write", p["denied"] + 1)
    dac.print_matrix(p["users"], p["matrix"])
