"""What was left for a trader: the price gap less extra freight, war insurance, and delay, for each offer from Iraq."""
from inputs import *
from inputs import _interp

freight = lambda day: (ws_in(day) - ws_out(day)) * PER_WS                                      # extra cost of loading inside
insurance = lambda day, i=1: cover(day, i) * _interp(day, SHIP_VALUE) * 1e6 / CARGO            # one premium on the ship
def month_spread(day, load):
    """Fall in Dubai crude between the loading month and the next one, as priced on the day."""
    n = (pd.Period(load) - T(day).to_period('M')).n
    return price(f'dubai_{n+1}', day) - price(f'dubai_{n+2}', day)
delay = lambda day, load: 3/30 * max(month_spread(day, load), 0)                               # three extra days

def windows():
    o = pd.read_csv(PRIVATE/'offers.csv', dtype={'load': str})
    usual = (monthly('basrah_medium') - monthly('saudi_medium'))['2025-10':'2026-03'].mean()
    saudi = monthly('saudi_medium')
    o['outside'] = [saudi[pd.Period(m)] + usual if np.isnan(p) else p for m, p in zip(o.load, o.outside)]     # estimate where none was reported
    o['gap'] = o.outside - o.inside
    o['freight'] = [freight(d) for d in o.announced]
    o['insurance'] = [insurance(d) for d in o.announced]
    o['delay'] = [delay(d, m) for d, m in zip(o.announced, o.load)]
    o['left'] = o.gap - o.freight - o.insurance - o.delay
    o['cargo_cover'] = [cover(d) * (price('dubai_1', d) + p) for d, p in zip(o.announced, o.inside)]            # war cover on the oil itself
    o['ins_low'], o['ins_high'] = [insurance(d, 0) for d in o.announced], [insurance(d, 2) for d in o.announced]
    return o

def october():
    """The October offer, $34.5 below the benchmark, under each set of terms a trader might have faced."""
    d, m, gap = '2026-09-29', '2026-10', 34.5
    f, i, w = freight(d), insurance(d), delay(d, m)
    c = cover(d) * (price('dubai_1', d) - gap)
    one = month_spread(d, m); two = price('dubai_1', '2026-10-01') - price('dubai_3', '2026-10-01')
    wait = 10 * (day_rate_out(d) / CARGO + one / 30)
    row = lambda terms, gap=gap, f=f, i=i, w=w: dict(terms=terms, gap=gap, freight=f, insurance_and_delay=i+w, left=gap-f-i-w, cargo_million=(gap-f-i-w)*CARGO/1e6)
    late = lambda terms, day, g: row(terms, g, freight(day), insurance(day), delay(day, m))
    return pd.DataFrame([row('Half the ship premium rebated', i=.5*i), row('One ship premium, published freight'), row('War cover on the cargo as well', i=i+c),
        row('Two ship premiums', i=2*i), row('Two ship premiums and cargo cover', i=2*i+c), late('16 October prices', '2026-10-16', 30.0), late('23 October prices', '2026-10-23', 24.5),
        row('Pricing one month apart', gap-one), row('Pricing two months apart', gap-two), row('Ten more days of waiting', w=w+wait)])

def months(o):
    return o[o.load >= '2026-07'].groupby('load')[['gap','freight','insurance','delay','left']].mean()

def insurance_cases(x):
    """$ a barrel of war cover on each offer, under each insurance arrangement."""
    i, c, h = x.insurance, x.cargo_cover, x.ins_high
    return {'One ship premium, 50% rebate':.5*i,'One ship premium, middle quote':i,'One ship premium, top quote':h,'Ship with 50% rebate, plus cargo cover':.5*i+c,
     'Ship and cargo cover, middle quote':i+c,'Two ship premiums, middle quote':2*i,'Ship and cargo cover, top quote':h+h/i*c,'Two ship premiums and cargo cover':2*i+c}

def arrangements(o):
    """July to January average under each insurance arrangement."""
    x = o[o.load >= '2026-07']; R = []
    for n, s in insurance_cases(x).items():
        g = x.assign(s=s).groupby('load')[['gap','freight','s','delay']].mean()
        R.append(dict(arrangement=n, insurance=g.s.mean(), left=(g.gap-g.freight-g.s-g.delay).mean(), months_freight_larger=int((g.freight > g.s).sum())))
    return pd.DataFrame(R)

if __name__ == '__main__':
    o = windows(); RESULTS.mkdir(exist_ok=True)
    for n, t in (('october', october().set_index('terms')), ('months', months(o)), ('insurance_arrangements', arrangements(o).set_index('arrangement'))):
        t.round(2 if n == 'months' else 1).to_csv(RESULTS/f'{n}.csv'); print(t.round(1).to_string(), '\n')
