"""Two checks on the crossing: reported ship deals against published freight, and matched price pairs against the cost of getting out."""
from margin import *

def trip_days():
    """Days that turn $ a day into $ a barrel, fitted on dates when the Baltic gives both."""
    d = [x for x in WS if x in DAY_IN]
    a = np.array([(WS[x][0]-WS[x][1])*PER_WS*CARGO for x in d]); b = np.array([DAY_IN[x]-DAY_OUT[x] for x in d])
    return float((a*b).sum()/(b**2).sum())

DEALS = [ # date, ship, unit, low, high, whether the source says it loaded inside, source
 ('2026-06-25','Nissos Kea','day',439e3,439e3,True,'Seatrade Maritime'),('2026-08-07','Angola Prosperity','day',510e3,510e3,True,'Seatrade Maritime'),
 ('2026-08-07','Reliance deal','lump',23e6,25e6,True,'Reuters via Gulf Times'),('2026-09-11','Front Otra','day',530e3,530e3,False,'Seatrade Maritime'),
 ('2026-09-11','Olympic Life','day',603e3,603e3,False,'Seatrade Maritime'),('2026-09-17','DHT Bronco','day',740e3,740e3,False,'Seatrade Maritime'),
 ('2026-09-22','Kuwait Prosperity','ws',1350,1350,False,'Riviera')]
def deals():
    p = pd.read_csv(PRIVATE/'deals.csv'); D = DEALS + [(r.date, r.ship, 'ws', r.low, r.high, True, 'licensed') for r in p.itertuples()]; days = trip_days(); R = []
    for d, ship, unit, lo, hi, inside, src in sorted(D, key=lambda r: r[0]):
        f = {'ws':lambda x: (x-ws_out(d))*PER_WS, 'day':lambda x: (x-day_rate_out(d))*days/CARGO,
             'lump':lambda x: (1200-ws_out(d))*(x/CARGO_TONNES/12)/100/BARRELS_PER_TONNE}[unit]       # WS1,200 and the lump sum give the India base rate
        R.append(dict(date=d, ship=ship, loaded_inside=inside, extra_low=f(lo), extra_high=f(hi), published=freight(d), source=src))
    return pd.DataFrame(R)

def pairs(o):
    """Same crude, both sides of the strait, prices within 14 days. September's outside prices are floors."""
    s = o[o.announced == '2026-09-02']
    P = [('Qatar',6,7,-15)] + [('September',r.outside,r.outside,r.inside) for r in s.itertuples()] + [('December',-8,-8,-29.2),('December',-13,-13,-33)]
    P = pd.DataFrame(P, columns=['group','out_low','out_high','inside']); P['gap_low'], P['gap_high'] = P.out_low-P.inside, P.out_high-P.inside
    return P

def gap_against_cost(o):
    P = pairs(o); R = []
    for name, g, days in (('Qatar, late August','Qatar',['2026-08-28']),('Iraq, September','September',['2026-08-28','2026-09-02']),
                          ('Iraq, December, costs to 2 December','December',['2026-11-19','2026-12-02']),('Iraq, December, costs on 15 December','December',['2026-12-15'])):
        z = P[P.group == g]; f = [freight(d) for d in days]; c = [[freight(d)+insurance(d, i) for d in days] for i in range(3)]
        R.append(dict(pair=name, gap_low=z.gap_low.min(), gap_high=z.gap_high.max(), freight_low=min(f), freight_high=max(f), cost_low=min(c[0]), cost_middle=np.mean(c[1]), cost_high=max(c[2])))
    return pd.DataFrame(R)

if __name__ == '__main__':
    o = windows(); d = deals(); print('trip days', round(trip_days(), 1))
    print(d.round(1).to_string()); g = gap_against_cost(o); print(g.round(1).to_string())
    d[d.source != 'licensed'].round(1).to_csv(RESULTS/'ship_deals.csv', index=False); g.round(1).to_csv(RESULTS/'gap_against_cost.csv', index=False)
