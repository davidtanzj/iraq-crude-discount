"""Inputs. Public freight, insurance, and ship values are typed in below. Licensed prices are read from private/, which is not in the repository.

private/series.csv    date, series, value    dubai_1, dubai_2, dubai_3 (futures by month), ship_earnings (Gulf to China, $ a day),
                                             saudi_medium and basrah_medium (monthly official prices, dated by loading month)
private/offers.csv    window, announced, load, inside, outside, how
private/deals.csv     date, ship, low, high (Worldscale)
"""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent
PRIVATE, RESULTS, FIGS = ROOT/'private', ROOT/'results', ROOT/'report'/'figs'
T = pd.Timestamp
BARRELS_PER_TONNE, BASE, CARGO_TONNES = 7.09, 20.21, 270_000      # BASE is $ a tonne at Worldscale 100, Gulf to China
CARGO = CARGO_TONNES * BARRELS_PER_TONNE
PER_WS = BASE / 100 / BARRELS_PER_TONNE                             # $ a barrel for each Worldscale point

if not (PRIVATE/'series.csv').exists():
    raise SystemExit('The licensed prices are not included. See the notes in code/inputs.py for the files needed in private/.')
_s = pd.read_csv(PRIVATE/'series.csv', parse_dates=['date'])
SERIES = {n: g.set_index('date').value.sort_index() for n, g in _s.groupby('series')}
price = lambda name, day: float(SERIES[name].asof(T(day)))
monthly = lambda name: pd.Series(SERIES[name].values, index=SERIES[name].index.to_period('M'))

# Baltic Exchange weekly reports: Worldscale rates loading inside and outside the strait
WS = {'2026-05-01':(408.13,150),'2026-05-22':(402.5,130.2),'2026-07-03':(293.89,155),'2026-07-10':(345,176),'2026-07-24':(386.78,148.6),
 '2026-07-31':(424.33,164.5),'2026-08-21':(570,216.67),'2026-08-28':(631.67,230.5),'2026-09-04':(677.22,272.5),'2026-09-11':(929.44,543.43),
 '2026-09-18':(1140,806.43),'2026-10-02':(1203.75,778.57),'2026-10-09':(1318.75,841.07),'2026-10-16':(1281.25,776.43),'2026-10-23':(1208.13,620),
 '2026-11-20':(1023.75,328.5),'2026-11-27':(1033.75,336.94),'2026-12-04':(987.81,309.06),'2026-12-15':(714,278.63)}
# The same reports: earnings in $ a day
DAY_OUT = {'2026-07-10':160600,'2026-07-24':120750,'2026-07-31':138400,'2026-08-21':197800,'2026-09-04':261800,'2026-09-11':465764,
 '2026-09-18':870947,'2026-10-09':912660,'2026-10-16':837569,'2026-10-23':656587,'2026-11-27':336098,'2026-12-04':304580}
DAY_IN = {'2026-07-10':344250,'2026-07-24':382397,'2026-07-31':423434,'2026-08-21':585000,'2026-09-04':704000,'2026-09-11':862150,
 '2026-09-18':1212503,'2026-10-09':1412594,'2026-10-16':1370193,'2026-10-23':1287851,'2026-11-27':1100100,'2026-12-04':1048523}
def _interp(day, table):
    x = [T(d).toordinal() for d in table]
    return float(np.interp(T(day).toordinal(), x, list(table.values())))
ws_in = lambda day: _interp(day, {d: r[0] for d, r in WS.items()})
ws_out = lambda day: _interp(day, {d: r[1] for d, r in WS.items()})
def day_rate_out(day):
    """Outside earnings: Baltic from its first date, the licensed series before that."""
    return price('ship_earnings', day) if T(day) < T(min(DAY_OUT)) else _interp(day, DAY_OUT)

# Value of a five-year-old supertanker, $ million (Signal Group), and war cover as a share of it: low, middle, and high quote
SHIP_VALUE = {'2025-11-28':118.0,'2026-08-28':155.2,'2026-11-27':214.2}
COVER = {'2026-05-03':(.03,.04,.05),'2026-06-30':(.01,.02,.03),'2026-08-03':(.075,.0875,.10),'2026-08-28':(.03,.055,.08),'2026-09-02':(.03,.055,.08),
 '2026-09-22':(.06,.075,.09),'2026-09-29':(.06,.075,.09),'2026-10-16':(.06,.08,.10),'2026-10-23':(.06,.08,.10),'2026-11-19':(.06,.08,.10),
 '2026-12-02':(.06,.08,.10),'2026-12-23':(.05,.07,.10)}
cover = lambda day, i=1: COVER[max(d for d in COVER if d <= day)][i]
