# Inside Iraq's $35 crude discount: was the money in the oil or the ship?

In 2026 Iraq offered crude loading inside the Strait of Hormuz at around $35 a barrel below the benchmark. The oil looked cheap, but at published freight rates most of the margin was in the ship.

A trader who already had a supertanker could have kept an estimated $26 a barrel on average from July to January, about $23 of it from the ship and $3 from the oil. The ship stays ahead unless ships really earned less than about 45% of the published rate. These are estimates from offers and quoted costs, not profits anyone reported.

The full report is [here](report/IraqCrude_DiscountMargin_Report.pdf).

## What is here

| Folder | Contents |
|---|---|
| `report/` | The report, its LaTeX source, and the charts |
| `code/inputs.py` | Public freight rates, insurance quotes, and ship values, and the loader for licensed prices |
| `code/margin.py` | What was left on each offer, and under each set of terms |
| `code/oil_or_ship.py` | The margin split into oil and ship, and the test against lower freight rates |
| `code/crossing.py` | Ship deals against published freight, and price pairs against the cost of crossing |
| `code/payback.py` | How long a closure has to last for a ship to pay for itself, and what past one-year hires earned |
| `code/story_charts.py` | The charts |
| `results/` | Rounded results |
| `geo/` | Country outlines from Natural Earth (public domain) |

## Data

Some prices come from a licensed terminal and are not included, so `margin.py`, `crossing.py`, `oil_or_ship.py`, and `payback.py` won't run without them. The top of `code/inputs.py` lists the files they need. Every public source is listed in the report's appendix.

To run it with those files in `private/`: `pip install pandas matplotlib`, then `python code/margin.py`, `python code/crossing.py`, `python code/oil_or_ship.py`, `python code/payback.py`, and `python code/story_charts.py`. The charts use the Latin Modern fonts.
