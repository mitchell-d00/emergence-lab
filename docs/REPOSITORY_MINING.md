# Mining Mitchell’s repositories for Emergence Lab

Review date: 17 December 2026. Scope: all **56 owned repositories** returned by the account inventory. Every default-head README and recursive file inventory was retrieved successfully; GitHub truncated the first Combined MPLPB recursive tree response; subtree reads complete that inventory separately. The account contains games, research frameworks, operating tools and papers, so an inventory pass does not imply that every repository supplies reusable browser code.

[The machine-readable index](repository-mining.json) records all 56 names, pinned revisions, file counts and README hashes. Focused source reading covered the implementations below. No claim is made that every source file or every project’s tests was audited or executed.

## Patterns carried into v1.5

| Source | Concrete pattern inspected | Application in this lab |
| --- | --- | --- |
| [Pendulums](https://github.com/mitchell-d00/Pendulums/blob/4c499087634e0ff0f4201f432c190ade51faaee0/app.js) | `drawEnergy`, `session`, `parseSession`, `loadJSON`: bounded measured histories, settings plus actual state, validation before replacement | Population/cell charts and explicit active-experiment contents; paused imports |
| [Puzzle Parlour](https://github.com/mitchell-d00/Puzzle-Parlour/blob/490ba918aa703a2a4c3ffe3c0ec4f1a139ba46b0/index.html) | Local teacher, optional hints, Maze Runner’s trace/swipe/pad controls and measured goals | Optional mini discoveries, recipe instructions and retained touch play surfaces |
| [Mitchell Tech](https://github.com/mitchell-d00/Mitchell-Tech-V120.2-A-self-teaching-scientific-and-graphing-calculator-/blob/d6f6ccb4fddf11890c0b6b5aaa510157e7308ac6/index.html) | Mr E’s Run example / Next step lessons, local notebook state, contextual teaching | Runnable starting points, explanations of new save/compare controls and measured completion conditions |
| [Give It Back: The RPG](https://github.com/mitchell-d00/Give-It-Back-The-RPG/blob/0ccc405ce2c31e5ea6a2005ed6b15785b432ba34/index.html) | `Q.note`, `Q.flag`, prior-choice checks in encounters and the retained journal | Spring → thicket, relic → traveler, outlook → shrine consequences with journal entries |
| [Adventure Seed](https://github.com/mitchell-d00/Adventure-Seed/blob/a380b738774b24a9812e522d8c98b52473a20a63/index.html) | Seeded exploration and portable browser-game structure | Reproducible world recipes without an account or model dependency |
| [Scope Scan](https://github.com/mitchell-d00/Scope-Scan/blob/a84be94f75bc5e2eedacb77f1132e7c4e79f5cbf/scope_scanner_join/model.py) | Measured traces, declared selection policy and recorded elimination reasons | Actual tile-domain reductions retain source, target, removed shapes and edge constraint |
| [Portable Evidence Runtime](https://github.com/mitchell-d00/portable-evidence-runtime/blob/6d3b789328f1909fe5eafb9d1dfd58828674f875/src/engine.js) | Explicit format, record-shape checks, import/export boundaries | Versioned experiment files with explicit exclusions; not a claim that a user-authored file is authenticated evidence |
| [Scatter](https://github.com/mitchell-d00/scatter-sandbox-and-test-harness/blob/90c67717abb55846084993c71a7c0e32d2c1ce06/index.html) | Preview / frozen batch / separately inspectable outcomes UI | Frozen A/B checkpoints and downloadable contrast reports; the lab does not call Scatter or write to repositories |

## Additional source review

- [Mitchell D Chess](https://github.com/mitchell-d00/Mitchell-D-Chess-/tree/facbdb1ab17ef9751fc2abbffc645955db6ddade): board-first layout and separate lesson task/feedback surface support keeping the lab’s experiments playable while teaching is optional.
- [Lords & Domains](https://github.com/mitchell-d00/Lords-and-Domains/tree/345eb43616874726967c64d2b999594497bb4fec): separate terrain, highlights and view rendering reinforce keeping model rules separate from presentation.
- [Hollow King](https://github.com/mitchell-d00/Hollow-King-A-roguelike-that-runs-right-in-your-browser.-/tree/be67080135232c00e5cdf4138fbe5f9404738b8e): legal movement, saved state and a separate HUD reinforce the existing world interface.
- [Brute Flies](https://github.com/mitchell-d00/Brute-Flies/tree/8ab3b5b3f7ba958d058867014c4b9ff6b938e2ec): separate 3D view and trace panels are useful precedents for displaying a model alongside its measurements. No fly behavior was transplanted into ecology.
- [Channel Wars](https://github.com/mitchell-d00/channel-wars/tree/c06789fb28e11fffff4fa89b4405f9b0c825f657): bounded history, audience chart and separate operating log. This lab charts only observed samples; it does not fill empty history with illustrative data.
- [Python Animation](https://github.com/mitchell-d00/Python-Animation-/blob/b3555128555fc34dfd4cf8f285f80151eaa56abc/ghost_party/scene.py): time-based `draw(t)` is a useful reminder to separate simulation time from display pace. No Python or rendered animation assets are required at runtime.

These are adaptations of Mitchell’s existing design and code patterns. Emergence Lab retains its own small JavaScript engines; it does not embed the other applications or add their runtime dependencies. The other repositories were read for purpose, boundaries and potential relationships in the inventory pass; they were not imported wholesale.
