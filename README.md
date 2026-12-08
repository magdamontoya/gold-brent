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

## What is actually in this repository, today

This is a research register with its data collection running and no completed study
yet. Nothing below is a folder that is coming later; it is the file list.

| File | What it does |
|---|---|
| [`HYPOTHESES.md`](HYPOTHESES.md) | The register. Nine hypotheses, each with its mechanism and its acceptance bar written before any test. |
| `signal_log.py` | Appends one row per instrument per closed H1 bar to `data/signal_log.csv`. Forward record for hypothesis 9. Started 8 December 2026. |
| `carry_scan.py` | Reads the broker's swap rates for every symbol and annualises them as a percentage of notional. First data for hypothesis 1. |
| `data/export_daily.py` | Writes MetaTrader 5 daily bars to CSV. |
| `data/daily_GOLD.csv` | 800 daily bars, 2023-10-26 → 2026-12-01. Frozen. |
| `data/daily_BRENT.csv` | 800 daily bars, 2023-10-27 → 2026-12-01. Frozen. |
| `data/daily_WTI.csv` | 800 daily bars, 2023-10-11 → 2026-12-01. Frozen. |

No hypothesis has a completed out-of-sample result yet. The status table says which,
and says it plainly rather than by omission.

---

## Status of each hypothesis

| # | Hypothesis | Mechanism | Status |
|---|---|---|---|
| 1 | Carry and curve structure | Storage and convenience yield | Data collection not started |
| 2 | Brent–WTI spread reversion | Physical arbitrage: transport and substitution | **Exploratory finding, no out-of-sample** |
| 3 | Volatility-scaled sizing | Volatility clusters; direction does not | Measured in-sample |
| 4 | Narrative versus physical | Headlines report events; price responds to balance | Not tested |
| 5 | Real-yield regime conditioning | Gold's opportunity cost is the real yield | Not tested |
| 6 | Positioning extremes (COT) | Crowding exhausts marginal buyers | Not tested |
| 7 | Energy seasonality | Refinery and demand calendar | Not tested, expected to fail |
| 8 | Inventory and flow | Physical balance, not sentiment | Not tested |
| 9 | Dashboard direction note, forward | Tests a claim already in the source | **Logging since 8 Dec 2026, nothing scored** |

Full statements, with acceptance bars and commit dates, in
[`HYPOTHESES.md`](HYPOTHESES.md).

---

## Three things this repository does that most do not

**Acceptance criteria are written before the result is seen.** Each hypothesis states
its bar in `HYPOTHESES.md`, with a commit date. A bar that moves after the result is
known is not a bar. Hypothesis 9 is the clearest case: its bar, its three horizons and
its definition of failure were committed before the first row of its data existed.

**Nulls stay in.** Hypothesis 7 is recorded as expected to fail and is being run to
document the failure. Hypothesis 2 is labelled exploratory with its data-mining problem
stated in its own entry. The "Rejected, and why" section at the end of the register
exists so that nobody, including a later version of the author, repeats a week of work
that already came back empty.

**Costs come from the tick file, not from a parameter.** See below.

The backtest engine and its controls — next-bar execution, bid/ask fills from the tick
file, stop-before-target on intrabar ambiguity, and the negative, positive and lookahead
controls that produced the R² = 0.0001 result quoted above — live in
[execution-analysis](https://github.com/magdamontoya/execution-analysis), in `bt_core.py`
and `test_bt.py`. They are not duplicated here. When a hypothesis in this register
reaches a backtest, it will import them rather than reimplement them.

---

## Costs are measured, not assumed

On this broker's feed, spread consumes 2.9% of a five-minute bar's range in gold and
14.4% in Brent: a five-fold difference that decides which instrument an intraday idea
can run on at all.

Carry is measured too. A spread trade in crude pays or receives swap on both legs every
night, and over a 13-day holding period that can exceed the price move the trade is
aiming for. Most spread studies ignore it. This one does not.

---

## Running what is here

```bash
pip install pandas numpy
python data/export_daily.py     # writes data/daily_*.csv
python carry_scan.py            # prints the swap curve
python signal_log.py            # appends one row per instrument per closed H1 bar
```

Those three scripts are the only code in this repository, and all three need a
MetaTrader 5 terminal on Windows. Anything that touches a live feed is confined to
them; they write frozen files, and the analysis that follows reads those files and
never a live feed, so two runs of the same study give the same answer.

`signal_log.py` expects the dashboard module at `C:\diversifica\dashboard`, overridable
with the `DASHBOARD_DIR` environment variable. It imports that module rather than
reimplementing its signal, so the log records what the system actually decided.

---

## What this repository is not

It is not a strategy, a product, or a track record. It is a register with its first
forward dataset accumulating. The honest summary so far: one exploratory finding needs
confirmation, one in-sample measurement is real but unusable on its own, and everything
else is unanswered. That list is expected to stay mostly unanswered, because most
hypotheses fail, and the point of writing the bar first is to be able to say so.
