# Paper Trading — step 7 of 8

The last step inside the Investment Lab, and the only one that runs on data the strategy has never
seen.

**In plain words:** a dress rehearsal on data nobody has seen yet. **It produces** out-of-sample
evidence and an operations checklist. **It prevents** finding the plumbing problems on day one of
funding.

A backtest tells you what a rule *would* have done; paper trading tells you what it *does* — on live
prices, with live universe changes, and with the delistings and corporate actions a historical file
has already tidied up.

Step 8, Production, is not here: a strategy leaves this repository when it is funded — real
capital, real monitoring, a real drawdown policy, step 8 of the KaxaNuk Strategy Template — and
where that is depends on whose desk it is.

> **This file is the gate, not a log.** `JOURNAL_N.md` means an append-only dated record inside an
> experiment folder; this document is a contract — what graduation means and what has to be true
> before it happens — so it carries a different name to keep the two from being confused.

## What graduation means

An experiment is **promoted**, not copied, and only one that graduates.
`Paper_Trading/Paper_Trading_N/` mirrors the `Experiment_N` it came from, so the lineage of a
paper-traded book is never in question. The experiment notebook stays where it is, as the record of
how the rule was chosen.

## The gate

Strong backtest results are necessary and **not sufficient**, and they are read second. The gate
has two layers, read in order: **is the experiment done correctly**, and only then **does it earn
its place**. Every criterion is evidenced from the experiment's `FINDINGS_N.md` and from
[`../RESULTS.md`](../RESULTS.md).

### Soundness — is the experiment done correctly?

Each row cites its evidence; a row without evidence does not hold.

| # | Soundness criterion | Evidenced by |
| --- | --- | --- |
| S1 | **No survivorship bias** | the point-in-time universe: departed names kept in the seed, the security master, the usable date |
| S2 | **No look-ahead** | signals lagged, next-open fills, the blueprint's rule and predictions registered before any result |
| S3 | **No overfitting** | the trial count published, the sweep read as a curve, the control and the random books priced |
| S4 | **Costs and capacity stated** | turnover, commission, slippage, cash, and every assumption the engine does not model |
| S5 | **Reproducible** | the pipeline ran from a working copy whose data folders were emptied first, every Verify passing |

They are the five ways a backtest lies in [`../AGENTS.md`](../AGENTS.md), turned into what a reader
can check. A performance figure from an experiment that fails one of them means nothing: a
survivor-biased universe or a rule that saw the future beats its benchmark by construction.
Publishing the trial count is the minimum of S3, and the sign-off states whether the deflated
figure was also computed.

### Performance — does it earn its place?

| # | Performance criterion | Why it is on the list |
| --- | --- | --- |
| P1 | **Beats the benchmarks and its control on risk-adjusted return, over the whole window** — above every benchmark it reports against, *and* above its own control row. The control is the one its blueprint names: the same rule with one ingredient removed, trading on the rule's own rebalance dates | A strategy that only beats the index on raw return is usually just carrying more risk, and one that beats only a control trading on other dates has been compared on two things at once |
| P2 | **Attribution shows idiosyncratic alpha in both layers** — selection in the Brinson-Fachler cut, a residual the factor model cannot explain, and a selection story that survives the third pass on residual returns | If the return decomposes entirely into known factors, the honest product is a cheaper factor fund, not this |
| P3 | **Conclusions survive parameter perturbation** | A result that appears at one threshold and vanishes at the next is a sweep artefact. Read the direction across a sweep, never the single best cell |

### The outcomes

- **Graduates** — every soundness and performance criterion holds, and the owner signs it off in
  this file: the book is frozen and paper traded.
- **Sound and regime-dependent** — every soundness criterion holds; performance fails over the
  whole window but holds in named periods. The findings name the periods where it earned and where
  it failed, and the condition that tells them apart as far as the evidence goes. It may go to
  paper **on probation**, on the owner's sign-off: frozen unchanged, with its regime prediction, a
  period of at least 12 months and its review date registered in this file before day one, and
  read at the review against its index and its control — continue, stop, or a new experiment.
  **Paper alone never sends it to production.** Otherwise it may be paired with another signal in
  a later experiment, or used at a portfolio manager's discretion — the decision, and its risk, are
  theirs. Never a recommendation.
- **Not sound** — a soundness criterion fails: no conclusion is drawn; fix it and run again.

The sign-off stays a person's name and date. **Graduation is a decision, not a threshold that trips
automatically**, and the assistant never decides a gate. A named period is one the blueprint fixed
before the run, such as the sub-periods it judges the book on, never one cut afterwards around
where the book did well.

### P2 is evaluable here, and that is not universal

This stack has a real attribution stage, so "is this selection, or a factor tilt?" has an answer,
not an admission. A repository on a stack without step 6 has to substitute a beta-matched control
book or an explicit regression on the market, and name the substitute in the sign-off. **Here
there is no substitute to name, and so no excuse.**

Expect a *pass with a qualification* rather than a clean pass. A book whose excess return is
roughly half factor exposure and half idiosyncratic has passed P2, and has been told exactly how
much of it is not the idea. Surfacing that is what the criterion is for, not a reason to soften it.

## What a paper-trading run is

Unlike an experiment, this stage is **not** a notebook. It is a script that can be run on a
schedule, because the question is no longer "what would this have done" but "what does it hold
today, and how is it doing":

- reads the same refined panel the experiment did, refreshed;
- applies the graduated rule with **no re-fitting** — the parameters are frozen at graduation;
- writes the target book for the date, and appends to a running performance record;
- flags divergence from the backtest's expected behaviour: turnover, holdings count, exposure.

`daily_update.py` is the scheduler over every graduated book; `Paper_Trading_1/paper_trading_1.py`
is one graduated rule, frozen. Both carry their contract as a docstring and **no logic**: nothing
has graduated yet, and agreeing what the stage may and may not do is worth more than code written
before there is a book to run.

One rule in that contract is worth repeating, because it is the whole point of the stage: **a
paper-trading script re-fits nothing.** A run that tunes anything is a backtest wearing a costume,
and it re-introduces exactly the search that produces negative out-of-sample performance.

## Current status

**Nothing has graduated. Nothing has been tested.** This is the template; the first candidate
arrives when an experiment's `FINDINGS_N.md` can evidence criterion 1.

When one does, record it here: which experiment, which variant, which criteria it clears, and —
above all — which it does not and why. **The blocking items are the content of this section, not the
passing ones.**

**`Paper_Trading_1/` is named for the experiment it would mirror.** Experiment 1 is the benchmark,
so its graduation is not applicable and this folder is renamed for the experiment that actually
graduates. The convention is right; the number is a placeholder until then.
