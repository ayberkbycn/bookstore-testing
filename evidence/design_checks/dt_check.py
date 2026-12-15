# Step 3 check: full and reduced decision tables verified against the oracle.
# Run: python evidence/design_checks/dt_check.py
import itertools, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oracle import rate, ship
T,F=True,False
disc_full=[15,15,5,0,10,10,5,0]; ship_full=[0,0,0,0,500,500,1500,1000]
rows=list(itertools.product((T,F),(T,F),(T,F)))
ok=True
for i,(c1,p,x) in enumerate(rows):
    s_d = 12000 if c1 else 5000; s_s = 20000 if c1 else 5000
    # also check against every value in the partition near and far
    for sd in ((10000,12000,14999,15000,99999) if c1 else (0,5000,9999)):
        ok &= rate(sd,p,x)==disc_full[i]
    for ss in ((15000,20000,99999) if c1 else (0,5000,14999)):
        ok &= ship(ss,p,x)==ship_full[i]
    print(f"R{i+1} C1={c1!s:5} p={p!s:5} flag={x!s:5} disc={rate(s_d,p,x):2} (table {disc_full[i]:2})  ship={ship(s_s,p,x):4} (table {ship_full[i]:4})")
print("full tables match oracle:", ok)
# reduced tables: each reduced rule with '-' expanded must equal the action
D={ 'D1':((T,),(T,),(T,F),15),'D2':((F,),(T,),(T,F),10),'D3':((T,F),(F,),(T,),5),'D4':((T,F),(F,),(F,),0)}
S={ 'S1':((T,),(T,F),(T,F),0),'S2':((F,),(T,),(T,F),500),'S3':((F,),(F,),(T,),1500),'S4':((F,),(F,),(F,),1000)}
def chk(tbl, full):
    covered=[]
    for name,(a,b,c,act) in tbl.items():
        for combo in itertools.product(a,b,c):
            idx=rows.index(combo); covered.append(idx)
            assert full[idx]==act,(name,combo)
    return sorted(covered)==list(range(8))
print("discount reduced: consistent & complete & non-overlapping:", chk(D,disc_full))
print("shipping reduced: consistent & complete & non-overlapping:", chk(S,ship_full))
