"""How long a closure has to last for a ship to pay for itself, and what one-year hires earned in the past."""
from oil_or_ship import *

YEAR_HIRE, SHIP_PRICE, VISIT_DAYS = 120_000, 200e6, 14     # $ a day (Frontline, May 2026); $ (Bloomberg, September 2026); days a shuttle takes to go in, load, and leave (BRS)

def trader_cargo(o, paid=1.0, premiums=1):
    """Average $ a cargo, July to January, before the hire of the ship."""
    return (by_month(o.assign(insurance=premiums * o.insurance), paid).total.mean() + per_barrel(HIRE)) * CARGO
def seller_crossing(o, premiums=1):
    """Average $ a crossing for a seller with its own ship: the price gap less insurance. Leaves out crew, upkeep, and waiting."""
    g = o[o.load >= '2026-07'].groupby('load')[['gap', 'insurance']].mean(); return (g.gap - premiums * g.insurance).mean() * CARGO

def payback(o):
    R = []
    for terms, paid, n in (('One ship premium, published freight', 1, 1), ('One ship premium, half the published freight', .5, 1), ('Two ship premiums, half the published freight', .5, 2)):
        R.append(('Trader, one-year hire', terms, 365 * YEAR_HIRE, trader_cargo(o, paid, n), DAYS))
    for terms, n in (('One ship premium', 1), ('Two ship premiums', 2)): R.append(('Seller, ship bought', terms, SHIP_PRICE, seller_crossing(o, n), VISIT_DAYS))
    R = pd.DataFrame(R, columns=['who', 'terms', 'cost', 'each', 'days']); R['trips'] = R.cost / R.each
    return pd.DataFrame(dict(who=R.who, terms=R.terms, cost_million=R.cost/1e6, each_million=R.each/1e6, trips=R.trips, weeks=R.trips * R.days / 7))

# DHT Holdings, average spot earnings of its supertankers by quarter, $ thousand a day, from its quarterly results.
# Worked out and not reported: Q1 2015, Q2 2017, and Q1 2024. Q1 2019 is the rate on the 67% of days booked by early February.
SPOT = {2015:(60.7,52.3,59.6,62.2),2016:(62.6,53.3,20.3,34.3),2017:(40.9,18.0,17.5,19.6),2018:(20.2,11.9,18.5,34.8),2019:(37.2,26.2,24.3,59.2),2020:(66.4,92.1,44.9,19.2),
 2021:(18.7,10.2,7.4,16.9),2022:(11.9,21.2,22.0,63.8),2023:(54.6,64.8,44.7,43.6),2024:(54.2,52.7,43.7,38.2),2025:(36.3,48.7,38.7,69.5)}
# Date of report, one-year supertanker hire ($ thousand a day), first quarter of the year that follows, broker
HIRES = [('2015-02-05',42.5,'2015Q2','Weber'),('2015-06-26',47.5,'2015Q3','Weber'),('2016-01-07',51,'2016Q1','Weber'),('2016-07-15',35,'2016Q3','Weber'),('2017-01-06',30,'2017Q1','Weber'),
 ('2017-07-07',26,'2017Q3','Weber'),('2017-09-22',24.5,'2017Q4','Weber'),('2018-04-06',21,'2018Q2','Weber'),('2019-01-16',34,'2019Q1','Fearnleys'),('2019-07-05',35,'2019Q3','Weber'),
 ('2019-09-27',36,'2019Q4','Weber'),('2020-04-03',80,'2020Q2','Weber'),('2020-06-26',52.5,'2020Q3','Weber'),('2020-10-02',31.5,'2020Q4','Weber'),('2021-04-09',29,'2021Q2','Weber'),
 ('2021-10-08',25,'2021Q4','Weber'),('2022-01-05',24,'2022Q1','Fearnleys'),('2022-04-06',24,'2022Q2','Fearnleys'),('2022-09-22',40,'2022Q4','Fearnleys'),('2023-01-04',35,'2023Q1','Fearnleys'),
 ('2023-03-22',38,'2023Q2','Fearnleys'),('2023-11-01',38.5,'2024Q1','Fearnleys'),('2024-07-12',48,'2024Q3','Weber'),('2024-08-16',43,'2024Q4','Weber'),('2025-01-10',47,'2025Q1','Weber')]
def past_hires():
    s = pd.Series({pd.Period(f'{y}Q{i+1}'): v for y, q in SPOT.items() for i, v in enumerate(q)})
    R = pd.DataFrame(HIRES, columns=['date', 'hire', 'from_quarter', 'broker'])
    R['earned'] = [s[pd.Period(q):pd.Period(q)+3].mean() for q in R.from_quarter]; R['difference'] = R.earned - R.hire; return R

def shocks():
    """Share of a full year's hire earned so far, %. 2020: $80,000 a day and DHT. 2026: $110,000 and Frontline, with 68% of fourth-quarter days booked."""
    a = np.cumsum([92.1*91, 44.9*92, 19.2*92, 18.7*90]) / (80*365) * 100; b = np.cumsum([148.5*92, 562.6*92*.68]) / (110*365) * 100
    return pd.DataFrame({'months': [0, 3, 6, 9, 12], 'april_2020': [0, *a], 'july_2026': [0, *b, np.nan, np.nan]})

if __name__ == '__main__':
    P, H, S = payback(windows()), past_hires(), shocks()
    print(P.round(1).to_string(), '\n\n', H.round(1).to_string(), '\n\nhires that paid', (H.difference > 0).sum(), 'of', len(H), ' average difference', round(H.difference.mean(), 2), '\n\n', S.round(0).to_string())
    P.round(1).to_csv(RESULTS/'payback.csv', index=False); H.round(1).to_csv(RESULTS/'past_hires.csv', index=False); S.round(0).to_csv(RESULTS/'shocks.csv', index=False)
