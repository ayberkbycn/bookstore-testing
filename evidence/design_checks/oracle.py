# Step 2 check: boundary values and partitions verified against a spec-only oracle.
# Run: python evidence/design_checks/oracle.py
# Spec-only oracle (written from Section 4, not from the implementation)
def rate(s, p, c):
    if s < 0: raise ValueError
    if p: return 15 if s >= 10000 else 10
    return 5 if c else 0
def ship(s, p, e):
    if s < 0: raise ValueError
    if s >= 15000: return 0
    if p: return 500
    return 1500 if e else 1000
def total(s, p, c, e):
    return s - (s * rate(s, p, c)) // 100 + ship(s, p, e)

def run(label, f, *a):
    try: r = f(*a)
    except ValueError: r = "ValueError"
    print(f"{label:6} {f.__name__}{a} -> {r}")

run("BV-01", rate, -1, False, False); run("BV-01", ship, -1, False, False)
run("BV-02", rate, 0, False, False); run("BV-02", ship, 0, False, False); run("BV-02", total, 0, False, False, False)
run("BV-03", ship, 1, False, False)
run("BV-04", rate, 9999, True, False); run("BV-05", rate, 10000, True, False); run("BV-06", rate, 10001, True, False)
run("BV-07", ship, 14999, False, False); run("BV-08", ship, 15000, False, False); run("BV-09", ship, 15001, False, False)
run("BV-10", total, 10000, True, False, False); run("BV-11", total, 14999, True, False, False)
run("BV-12", total, 15000, True, False, False); run("BV-13", total, 9999, False, True, False)
print("EP-R1 exact:", 10000*15/100, " EP-R2 fractional:", 14999*15/100, "->", 14999*15//100)

# Orders oracle: stock=5, price=1000
for q in (-1, 0, 1, 4, 5, 6):
    ok = 1 <= q <= 5
    print(f"BV-Q q={q:2} ->", f"OK stock={5-q} total={total(q*1000,False,False,False)}" if ok else "ValueError stock=5")
print("BV-U1 price 0 -> ValueError; BV-U2 price 1 -> OK total", total(1,False,False,False))
print("BV-T1 stock 0, q=1 -> ValueError (1 > 0)")

# Partition completeness check over integer subtotals
import itertools
def part(s): return "S1" if s<0 else "S2" if s<10000 else "S3" if s<15000 else "S4"
seen={}
for s in range(-5, 20001):
    key=tuple(f(s,p,x) if s>=0 else "VE" for f in (rate,ship) for p,x in itertools.product((0,1),(0,1)))
    seen.setdefault(part(s),set()).add(key)
print("behaviours per partition (must be 1 each):", {k:len(v) for k,v in seen.items()})
