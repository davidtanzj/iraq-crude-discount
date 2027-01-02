"""Splits the estimated cash margin of a trader who already had a ship into the part from the oil and the part from the ship."""
from crossing import *
from margin import insurance_cases

HIRE = 50_000                                   # $ a day paid for a ship already held (assumed)
DAYS = trip_days()
per_barrel = lambda a_day: a_day * DAYS / CARGO

def split(o, paid=1.0):
    """Oil and ship, $ a barrel, for each offer, if ships really earned `paid` times the published rates.
    oil  = price gap less insurance, delay, and the extra freight for loading inside
    ship = ordinary voyage from outside the strait less the hire, plus that extra freight"""
    x = o[o.load >= '2026-07']; extra = paid * x.freight
    ordinary = pd.Series([per_barrel(paid * day_rate_out(d) - HIRE) for d in x.announced], index=x.index)
    return x.assign(oil=x.gap - x.insurance - x.delay - extra, ordinary=ordinary, extra=extra, ship=ordinary + extra)

def by_month(o, paid=1.0):
    m = split(o, paid).groupby('load')[['oil', 'ordinary', 'extra', 'ship']].mean(); return m.assign(total=m.oil + m.ship)

def freight_test(o, shares=(1, .75, .5, 1/3)):
    """The July to January average if ships earned only a share of the published rates."""
    R = pd.DataFrame({s: by_month(o, s).mean() for s in shares}).T; R.index = [f'{s:.0%}' for s in shares]; R.index.name = 'share_of_published'
    return R.assign(ship_share=100 * R.ship / R.total)

def equal_at(o, a, b):
    """Share of published freight at which parts a and b of the average margin are equal. Both are linear in the share."""
    d = lambda s: (lambda m: m[a] - m[b])(by_month(o, s).mean()); return d(0) / (d(0) - d(1))

def equal_by_insurance(o):
    """Share of published freight at which the oil and the ship are equal, under each insurance arrangement,
    and with insurance and delay charged to the ship and not the oil."""
    x = o[o.load >= '2026-07']
    R = {n: equal_at(x.assign(insurance=c), 'ship', 'oil') for n, c in insurance_cases(x).items()}
    cost = x.assign(c=x.insurance + x.delay).groupby('load').c.mean().mean()
    d = lambda s: (lambda m: (m.ship - cost) - (m.oil + cost))(by_month(o, s).mean())
    R['Insurance and delay charged to the ship'] = d(0) / (d(0) - d(1))
    return pd.Series(R, name='equal_at_share_of_published').rename_axis('arrangement')

if __name__ == '__main__':
    o = windows(); M, F = by_month(o), freight_test(o)
    print(M.round(1).to_string(), '\n\n', F.round(1).to_string())
    print('oil and ship equal at', round(equal_at(o, 'ship', 'oil'), 3), ' oil and extra freight equal at', round(equal_at(o, 'extra', 'oil'), 3))
    M[['oil', 'ship', 'total']].round(0).astype(int).to_csv(RESULTS/'oil_or_ship.csv')      # whole dollars, because one input is licensed
    F.round(1).to_csv(RESULTS/'freight_test.csv')
    B = equal_by_insurance(o); print('\n', B.round(3).to_string()); B.round(2).to_csv(RESULTS/'equal_by_insurance.csv')
