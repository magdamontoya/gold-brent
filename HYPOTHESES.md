# Hypothesis register

Each entry is written before its test runs. The acceptance bar is fixed at that point
and does not move afterwards. A hypothesis that fails its bar stays here with its
result, because a register that only keeps the winners is a marketing document.

Dates are when the statement was committed, not when the result arrived.

---

## 1. Carry and curve structure

**Mechanism.** Holding physical crude or gold costs storage, insurance and finance, and
carries the risk of being long an asset nobody wants. A buyer of the futures contract
takes that risk off the holder's hands and is compensated for it. When the market is in
backwardation the compensation flows to the long; in contango it flows to the short.
This is not a pattern, it is a payment for bearing a real cost, and it is the most
documented return in commodity research.

**Why this account can measure it directly.** The broker's swap rates are a daily
observation of that compensation, in money, per lot, per night. Gold and Brent quote
separately and the sign flips with the curve. Six months of logged swap rates is a
curve-structure series that is not available from any public source.

**Prediction.** Returns to a long position are positively related to the carry it
receives, measured as swap per night divided by notional, and the relationship survives
after transaction costs.

**Acceptance.** Rank correlation between annualised carry and forward return positive
with |t| > 2 across both instruments, over at least 120 trading days, with the
relationship holding in both halves of the sample.

**Status.** Not tested. Requires `carry_log.csv` to accumulate. Logging must start
before anything else here, because the data only accrues forward.

---

## 2. Brent–WTI spread reversion

**Mechanism.** Brent and WTI are the same commodity priced at two delivery points. When
the spread widens beyond the cost of moving a barrel between them, it pays to move
barrels, and that flow closes the spread. The spread is bounded by physical arbitrage
in a way that the price of either crude is not.

**Prior finding, and its limits.** Measured on 600 daily bars: t = −3.56 on the
reversion coefficient, Ornstein-Uhlenbeck half-life 12.8 days, z-score +3.15 at the time
of measurement. This was **exploratory**. The parameters were fitted and evaluated on
the same data, and the acceptance bar below was written afterwards, which is exactly the
thing this register exists to prevent. It is recorded as a finding to confirm, not a
result.

**Prediction.** Half-life and reversion coefficient estimated on the first half of the
sample produce positive expectancy when applied unchanged to the second half, after
paying two spreads and the net carry of both legs.

**Acceptance.** Out-of-sample expectancy positive with t > 2 over at least 40 trades,
beating a random-entry benchmark at matched frequency running the same holding period,
with net carry included in every trade's P&L.

**The cost that usually gets skipped.** A spread trade pays swap on both legs for the
whole holding period. At a 12.8-day half-life and the swap rates this broker currently
quotes, that carry can exceed the price convergence the trade is aiming for. Any result
that omits it is not a result.

**Status.** Exploratory finding. Out-of-sample test is the first study in this
repository.

---

## 3. Volatility-scaled position sizing

**Mechanism.** Volatility clusters: large moves follow large moves, in every liquid
market that has been looked at. Direction does not cluster. So the forecastable quantity
is the size of the move, not its sign, and the place to use it is position sizing rather
than entry.

**Prior finding.** Next-day volatility R² = 0.30 (gold) and 0.35 (Brent), t = 15.7 and
17.5, on 598 daily observations each. In-sample. The same test found next-day direction
at R² = 0.0001.

**One caveat recorded against it.** An earlier specification returned R² = 0.82 on a
synthetic series built with constant volatility, where the correct answer is zero. The
cause was a dollar-denominated range tracking the price level rather than its
volatility. The fix was the scale-free `log(high/low)`. The bug was found by a negative
control, not by inspection, and it is the reason every test here carries one.

**Prediction.** Applying volatility-scaled sizing as an overlay to any other signal in
this repository improves risk-adjusted return without improving hit rate, since it
changes how much is risked and not what is traded.

**Acceptance.** Sharpe improves by at least 0.3 against fixed sizing on the same signal,
with hit rate statistically unchanged. If hit rate also moves, the overlay is doing
something it should not and the result is void.

**Status.** Measured in-sample. Needs out-of-sample confirmation and a host signal to
overlay.

---

## 4. Narrative versus physical

**Mechanism.** Headlines report events. Prices respond to balance. An attack on a tanker
is an event; whether barrels stopped moving is a balance question, and the two come
apart regularly. The physical market prices scarcity directly through freight rates,
time spreads and the premium of prompt physical cargoes over paper. When the headline
and the physical disagree, the physical is the one with barrels behind it.

**The observation that prompted this.** Over the weekend of 21–22 November 2026 there
were attacks on shipping near the Strait of Hormuz, a missile and drone assault on US
positions in Bahrain, and a Houthi claim on a Saudi refinery. Brent fell 1.8%. Atlantic
basin freight was down 60–70% from its October peak and the Dated Brent premium to paper
had collapsed from about $31 to about $1. A supply-disruption classifier scoring
headlines alone would have been wrong three times in one weekend.

**Prediction.** Returns following supply-disruption headlines are positive only in the
subset where the physical market confirms (time spread steepening into backwardation,
freight rising). In the contradicting subset, the headline carries no information or
negative information.

**Acceptance.** The difference in forward return between the confirming and
contradicting subsets exceeds zero with t > 2 at a fixed horizon chosen in advance, over
at least 60 classified events, against 200 placebo event calendars of matched frequency.

**Status.** Not tested. Requires the headline classifier, Brent time spreads and a
freight series.

---

## 5. Real-yield regime conditioning

**Mechanism.** Gold pays no coupon, so the cost of holding it is the real yield
forgone. That makes the real yield not one variable among many but the denominator of
the whole proposition. A signal that works when real yields are falling and fails when
they are rising would average to nothing across a sample containing both, and would be
discarded as useless when it is in fact conditional.

**Why this is worth running on past failures.** Every test in this programme so far has
pooled regimes. Real yields on inflation-protected Treasuries reached 2.903% in late
November 2026, a 24-year high. The gold of this regime is not the gold of two years ago,
and the pooled nulls may be hiding a conditional result in one half of the sample.

**Prediction.** At least one previously-null signal shows significant expectancy in one
real-yield regime and not the other, with the split defined by the sign of the trailing
change in real yields rather than by its level.

**Acceptance.** Difference in expectancy between regimes significant at t > 2, with the
regime definition fixed before the split and the same split applied to a random-entry
benchmark to confirm the regime itself is not producing the effect.

**The obvious trap, recorded in advance.** Testing many dead signals against many
possible regime splits will find something by chance. The number of signals and splits
tested is counted and reported, and the bar is adjusted for it. Without that count this
hypothesis is a licence to data-mine.

**Status.** Not tested.

---

## 6. Positioning extremes

**Mechanism.** When speculative positioning is overwhelmingly one-sided, the marginal
buyer has already bought. Further good news has nobody left to convince, while bad news
meets a crowded exit. The compensation is for providing liquidity to a crowd that needs
it.

**Data.** CFTC Commitments of Traders, published weekly and free, covering both gold and
crude.

**Prediction.** Forward returns are negatively related to the extremity of net
speculative positioning, measured as a percentile of its own trailing distribution
rather than as a raw level.

**Acceptance.** t > 2 on the relationship over at least 150 weekly observations, holding
in both halves, and surviving the fact that the report is published with a three-day
lag, which must be respected in the alignment.

**Status.** Not tested.

---

## 7. Energy seasonality

**Mechanism.** Refinery maintenance, driving season and heating demand follow the
calendar, and the calendar is known in advance. Any return would be compensation for
bearing inventory risk across a predictable demand swing.

**Prediction.** Crude returns differ systematically by month, beyond what random month
labels produce.

**Acceptance.** Monthly effect exceeds the 95th percentile of 200 placebo calendars with
randomly assigned month labels, over at least 10 years of data.

**Recorded scepticism.** A closely related hypothesis has already failed here.
Scheduled-event volatility in Brent was tested under a lagged-ATR regime control:
EIA inventories gave +1.3% excess range (t = +0.29) against a placebo band of −6.2% to
+7.5%, and payrolls +2.1% (t = +0.25). The placebo rejected at 4.0% against a 5%
theoretical rate, confirming the test was calibrated rather than blind. If a known
weekly event produces no measurable volatility effect, a monthly seasonal effect in
returns is a priori unlikely. This is expected to fail and is being run to document the
failure.

**Status.** Not tested.

---

## 8. Inventory and flow

**Mechanism.** Inventories are the physical balance made visible. A draw means
consumption exceeded supply; a build means the opposite. Unlike sentiment, this is
measured rather than inferred.

**Data.** EIA weekly petroleum status report, free API. For gold: ETF holdings and
central bank purchases, both published with a lag.

**Prediction.** The surprise component of inventory changes, measured against consensus
rather than against zero, carries forward information at horizons beyond the release
day itself.

**Acceptance.** t > 2 on the surprise coefficient at a horizon fixed in advance, with
the release-day move excluded so the result is not simply measuring the instant
reaction.

**Status.** Not tested.

---

## 9. The dashboard's direction note, tested forward

**This one differs in kind.** Hypotheses 1 to 8 ask whether a mechanism pays.
This one tests a claim that already exists, in writing, in the source of the
system that produces it. The code that computes the note carries this comment:

> pesos validados en 12 meses: ganan en los dos semestres y superan al azar
> (53.8% de acierto a 24 horas, frente al 48.8% de la tendencia D1+H1 sola)

That is a quantified claim with a commit date. It was measured in-sample, on the
same twelve months the weights were chosen on, which is the reason it needs a
forward test rather than another backtest.

**Mechanism.** The note is a weighted sum of four H1 quantities: relative ATR,
relative volume signed by the 12-hour return, 24-hour signed delta with a price
divergence term, and the sign of the sibling instrument's 12-hour return. Three of
the four are volatility or participation measures, and next-day volatility is the
one quantity in this repository that measured as forecastable (R² = 0.30 to 0.35,
hypothesis 3). So the note may carry information. Whether that information is
about *direction* is the open question, and the prior from hypothesis 3 is that it
is not.

**Why a forward log and not a backtest.** The note depends on the broker's tick
volume and on a sibling instrument, both read live. It cannot be reconstructed
faithfully from historical bars, and any attempt would be fitted on the same data
that chose the weights. A forward record, written bar by bar before the outcome
exists, is the only clean test available. The commit date is the evidence.

**Data.** `signal_log.py` appends one row per instrument per closed H1 bar, for
XAUUSD, NAS100, US30, SpotBrent and BTCUSD — every bar, signal or not, so the
denominator survives. Each row carries the note, the threshold and the four
component values in force at that moment, so a later change to the weights is
visible rather than silent, and any threshold can be scored without re-running
anything.

**Horizons, fixed now, before any row is scored.** 1 hour, 4 hours and 24 hours.
All three get reported every time. The primary is 24 hours, because that is the
horizon the claim above names. Reporting one of three after seeing all three is
the trap this register exists to prevent.

**Prediction.** Primary: the note, as a continuous variable, carries a positive
coefficient on the forward 24-hour return, pooled across instruments with
instrument fixed effects. Secondary: among rows where `plan` is not NONE, the
plan's direction matches the sign of the forward 24-hour return more often than
the unconditional base rate of that instrument over the same period.

**Acceptance.**
- Primary: t > 2 on the note coefficient, net of the spread recorded in the same
  row, holding in both halves of the sample split by date.
- Secondary: hit rate above the base rate by more than its own standard error,
  with the base rate computed from the same rows rather than assumed to be 50%.
- Both reported with mean return alongside hit rate. A hit rate without an
  expectancy is not a result: this repository has already measured 61.2% sign
  accuracy carrying only t = +1.75 on returns, which is frequent small wins paid
  for by infrequent large losses.

**Power, and how long this takes.** Detecting 53.8% against a 50% base rate at
80% power needs roughly 1,360 thresholded observations. How often the note clears
40 is itself unknown and the log will measure it; at 24 bars a day across five
instruments the continuous test reaches useful power far sooner than the
thresholded one, which is why the continuous test is primary. No result is to be
read before the primary test has 90 days of rows. Looking early and stopping at a
good number is the same error as moving the bar.

**What failure looks like, stated now.** A note coefficient indistinguishable from
zero would mean the 53.8% was an in-sample artefact of choosing four weights on
twelve months of data. That is the most likely outcome given hypothesis 3, it
would be worth publishing, and it would retire the note as a directional tool
while leaving it intact as a volatility and participation summary.

**Status.** Logging from 8 December 2026. No rows scored. Acceptance bar committed
before the first row existed.

---

## Rejected, and why

Price-based directional signals: moving average crossovers, RSI thresholds, candle
patterns, breakout rules without a volatility condition.

These were tested as six strategies across two instruments and three timeframes on tick
data with measured costs. None beat a random-entry benchmark running identical stop and
target geometry. The measured direction R² of 0.0001 says there is nothing in price
alone to find, and no amount of parameter adjustment changes that.

They are recorded here so that nobody, including a later version of the author, spends
another week on them.
