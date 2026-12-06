# Show an ICM pipeline in a node map

The canvas is a generated view. Each stage card shows its actions, the handoff the next stage receives, and a link to the work it produces, with visible blue decision cards. The dialog opens with a concrete question for chat. Evidence and routes are available below it. Agreed answers and reviewed artifacts belong to the run. The map reads them when regenerated.

## Files

Create a normal ICM workspace. In its root, add `workflow-map.json` as a catalogue with `title`, `status`, `key`, and ordered relative paths in `stages`. Each path points to a stage's `CONTEXT.md`. In each contract include a fenced `workflow-stage` JSON block with these fields:

- `key`, `title`, `inp`, `deliver`, `accept`. Keys are unique and contain no dots.
- `actions`, an ordered array of human-readable actions.
- Optional `artifact`, with a workspace-relative `href`, a `label` and optional `image: true` for an inline preview.
- `nodes`, with `in`, `end`, and decision IDs. Each node has `edges`, an array of `[outcome, target]` pairs. Targets are local IDs or `stage-key.node-id`. Optional `answer` is an actual agreed answer or an observed answer when reporting a source replay. Attribute an observed answer explicitly. Optional node `artifact` puts the work beside that decision.
- `records`, keyed by the decision IDs. Include `title`, optional `prompt`, `how`, optional `example`, optional workspace-relative `link`, and optional `source` pairs of label and path or URL.

The Markdown above the block is the stage contract. Keep answers there or in the structured block, whichever you use as the canonical run record. Avoid copying them twice. Keep instructional claims, questions only the absent instructor can answer, and new owner decisions distinguishable.

Generate from the fork root:

```sh
python3 scripts/workflow_canvas.py path/to/workspace/workflow-map.json
```

This writes `workflow-map.html` beside the catalogue. Open it at sidebar width, check the stage outputs and outcomes, and link the rendered map. Update the contract or run record before regenerating. Click a blue card, discuss it in chat, record the agreed answer and show the work for review.
