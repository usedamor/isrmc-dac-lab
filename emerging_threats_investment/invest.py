"""Independent Work No. 4, variant 7: efficiency of an information security investment.
Follows Table 1 of the guideline. Amounts in million UAH.  Run: python3 invest.py"""
V7 = dict(C=[20.5, 5, 18, 5, 7, 7], r=0.30, tco_t=50, ale=30, e=0.80, tco_f=[45, 40, 35, 30, 29])
TABLE1 = dict(C=[2.358048, 0.369785, 0.707414, 0.707414], r=0.14, tco_t=26.383744, ale=29.565, e=0.85,
              tco_f=[25.079982, 21.820576, 19.864933])

def npv(flows, r):
    """flows[0] is paid today and is not discounted (formula 2)."""
    return sum(cf / (1 + r) ** k for k, cf in enumerate(flows))

def irr(flows, lo=-0.95, hi=10.0):
    """Rate where NPV = 0 (formula 4), by bisection; None if there is no sign change."""
    if npv(flows, lo) * npv(flows, hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv(flows, lo) * npv(flows, mid) > 0 else (lo, mid)
    return (lo + hi) / 2

def payback(flows, r=0.0):
    """First year when the cumulative (discounted) flow reaches zero; None if never."""
    total = 0
    for k, cf in enumerate(flows):
        total += cf / (1 + r) ** k
        if k and total >= 0:
            return k
    return None

def model(d, double_tco=True):
    """double_tco=True: AS = ALE*E - TCO_F, as in Table 1.
    double_tco=False: AS = ALE*E - AC, formula (7), with AC taken as the yearly cost C_in, so C_in is not subtracted again."""
    years = range(1, len(d["C"]))
    B = [d["tco_t"] - d["tco_f"][k - 1] for k in years]
    if double_tco:
        AS = [d["ale"] * d["e"] - d["tco_f"][k - 1] for k in years]
        net = [a + b - d["C"][k] for a, b, k in zip(AS, B, years)]
    else:
        AS = [d["ale"] * d["e"] - d["C"][k] for k in years]
        net = [a + b for a, b in zip(AS, B)]
    flows = [-d["C"][0]] + net
    N = npv(flows, d["r"])
    return dict(B=B, AS=AS, benefit=[a + b for a, b in zip(AS, B)], flows=flows, npv=N, irr=irr(flows),
                pi=(N + d["C"][0]) / d["C"][0], pp=payback(flows), dpp=payback(flows, d["r"]), npv_costs=npv(d["C"], d["r"]))

def show(name, m):
    print(f"\n{name}")
    for k, v in m.items():
        print(f"  {k:10}", [round(x, 3) for x in v] if isinstance(v, list) else v if v is None else round(v, 4))

if __name__ == "__main__":
    show("Guideline Table 1 (check of the method)", model(TABLE1))
    show("Variant 7, method of Table 1", model(V7))
    show("Variant 7, formula (7) with AC = yearly implementation cost", model(V7, double_tco=False))
