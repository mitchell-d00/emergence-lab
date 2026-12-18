# A glider created and run through the browser API

`glider-api.js` is the runnable request. It creates a five-cell B3/S23 garden, compares survival at two enabled/disabled for four steps, then loads the initial garden into the UI and advances four exact generations. Running it replaces the visible experiment; save your work first.

- `glider-initial.experiment.json`: the portable starting experiment.
- `glider-after-four.experiment.json`: the portable result, paused and silent.
- `glider-survival-comparison.json`: frozen input, both outcomes and all measured series.
- `execution.json`: checked translation, actual counts and source/output SHA-256 values.

Observed: five cells before and after, translated by `[1,1]` at generation four. The comparison has five living cells in A and two in B at that point. This documents one executed deterministic case. It is not a general scientific finding or a claim that the API understands the result.
