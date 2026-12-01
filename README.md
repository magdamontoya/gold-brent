# gold-brent

**Commodity strategy research with a stated mechanism, a pre-registered bar, and published nulls.**

Two instruments: gold and Brent crude. One rule for what gets in.

---

## The rule

A hypothesis enters this repository with an economic mechanism written down first:
why should a return exist here, and who is paying it. A pattern in a chart is not a
mechanism. If the question "who pays me, and for bearing what?" has no answer, the
idea does not get tested, however good the backtest looks.

That rule exists because of an earlier result. Six price-based strategies were tested
on 27 million ticks of real broker data across two instruments and three timeframes.
None beat a random-entry benchmark running the same stop and target geometry. Next-day
direction measured R² = 0.0001 (t = −0.19) across 598 daily observations in each
instrument, while next-day volatility measured R² = 0.30–0.35 (t > 15).

Direction is not forecastable from price. Something else has to be paying.

---

## What is here

| Folder | Contents |
|---|---|
| `data/` | Frozen datasets. Broker ticks and daily bars, EIA inventories, CFTC positioning, futures curves. Nothing reads a live feed. |
| `engine/` | The backtest engine and its controls. Next-bar execution, bid/ask fills from the tick file, stop-before-target on intrabar ambiguity. |
| `hypotheses/` | One folder per hypothesis. Each carries `MECHANISM.md` before any code runs. |
| `results/` | Every result, including the nulls. Especially the nulls. |

---

## Status of each hypothesis

| # | Hypothesis | Mechanism | Status |
|---|---|---|---|
| 1 | Carry and curve structure | Storage and convenience yield | Not tested |
| 2 | Brent–WTI spread reversion | Physical arbitrage: transport and substitution | **Exploratory finding, no out-of-sample** |
| 3 | Volatility-scaled sizing | Volatility clusters; direction does not | Measured in-sample |
| 4 | Narrative versus physical | Headlines report events; price responds to balance | Not tested |
| 5 | Real-yield regime conditioning | Gold's opportunity cost is the real yield | Not tested |
| 6 | Positioning extremes (COT) | Crowding exhausts marginal buyers | Not tested |
| 7 | Energy seasonality | Refinery and demand calendar | Not tested |
| 8 | Inventory and flow | Physical balance, not sentiment | Not tested |

Full statements in [`HYPOTHESES.md`](HYPOTHESES.md).

---

## Three things this repository does that most do not

**Acceptance criteria are written before the result is seen.** Each hypothesis states
its bar in `MECHANISM.md`, with a commit date. A bar that moves after the result is
known is not a bar.

**Every test carries three controls.** A negative control on random or placebo data,
which must find nothing. A positive control with a known effect injected at known
magnitude, which must find it, because a null result from a blind test means nothing.
And an explicit lookahead check, verified numerically rather than assumed.

**Results are out-of-sample or labelled as not.** Anything fitted and measured on the
same data says so in its own title. Hypothesis 2 is the current example: a real finding
with no out-of-sample confirmation yet, and the table above says exactly that.

---

## Costs are measured, not assumed

Transaction costs come from the tick file, not from a parameter. On this broker's feed,
spread consumes 2.9% of a five-minute bar's range in gold and 14.4% in Brent: a
five-fold difference that decides which instrument an intraday idea can run on at all.

Carry is measured too. A spread trade in crude pays or receives swap on both legs every
night, and over a 13-day holding period that can exceed the price move the trade is
aiming for. Most spread studies ignore it. This one does not.

---

## Reproducing

```bash
pip install pandas numpy pyarrow
python engine/test_engine.py          # controls first, no market data needed
python hypotheses/02_brent_wti/run.py
```

The `test_*.py` files need no broker connection and run anywhere, including Colab.
Anything that touches MetaTrader 5 is confined to the scripts in `data/`, which write
frozen files; the analysis reads those files and never a live feed, so two runs of the
same study give the same answer.
