"""Static packet cross-check in integer dollars and cents, no desk imports."""
import csv
from pathlib import Path
from fractions import Fraction as F
with Path(__file__).with_name('packet.csv').open() as f:
    row,=csv.DictReader(f)
blocks=int(row['principal_usd_m'])*10_000
gap_cents=(F(row['close'])-F(row['stress']))*100
dollars=blocks*gap_cents/100
benefit=dollars*F(row['benefit_fraction'])
bound=int(row['approved_limit_usd_m'])*1_000_000
assert (blocks,gap_cents,dollars,benefit)==(4_000_000,200,8_000_000,2_000_000)
net=dollars-benefit
assert (net,bound-net,net*100/bound)==(6_000_000,-1_000_000,120)
print('USD',net,'signed room',bound-net,'use %',net*100/bound,'inclusive breach',net>=bound)
