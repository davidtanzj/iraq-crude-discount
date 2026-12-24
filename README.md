# Inside Iraq's $35 crude discount: how much could a trader actually keep?

In 2026 Iraq offered crude loading inside the Strait of Hormuz at around $35 a barrel below the benchmark. This project works out how much of that a trader could have kept after paying for the extra freight, war insurance, and delay.

The October offer of $34.5 left about $15 a barrel at published freight and one war premium on the ship. Changing a single term moves that to anywhere between $0 and $19, and from July to January the average was about $3. These are estimates from offers and quoted costs, not profits anyone reported.

The full report is [here](report/IraqCrude_DiscountMargin_Report.pdf).

## What is here

| Folder | Contents |
|---|---|
| `report/` | The report, its LaTeX source, and the charts |
| `code/inputs.py` | Public freight rates, insurance quotes, and ship values, and the loader for licensed prices |
| `code/margin.py` | What was left on each offer, and under each set of terms |
| `code/crossing.py` | Ship deals against published freight, and price pairs against the cost of crossing |
| `code/charts.py`, `code/story_charts.py` | The charts |
| `results/` | Rounded results |
| `geo/` | Country outlines from Natural Earth (public domain) |

## Data

Some prices come from a licensed terminal and are not included, so `margin.py`, `crossing.py`, and `charts.py` won't run without them. The top of `code/inputs.py` lists the files they need. Every public source is listed in the report's appendix.

To run it with those files in `private/`: `pip install pandas matplotlib`, then `python code/margin.py`, `python code/crossing.py`, `python code/charts.py`, and `python code/story_charts.py`. The charts use the Latin Modern fonts.
