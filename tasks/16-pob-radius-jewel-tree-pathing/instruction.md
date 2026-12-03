Optimize passive tree upgrades and radius jewel placement for `amazon_ice_shot.xml` using headless PoB2 analysis, and write your verified results to `tree_jewel_plan.json`.

## Input
- `amazon_ice_shot.xml` — Level 97 Amazon Ice Shot PoB2 build.

## Requirements
1. **Radius Jewel Placement (`controlled_metamorphosis`)**:
   - Rank passive jewel sockets and rings for **`Controlled Metamorphosis`** optimizing DPS (`FullDPS` / default DPS stat).
   - Record the #1 placement: `socket_node_id` (int), `ring_label` (string), `socket_allocated` (bool), and `top_notable_names` (sorted list of notable names allocated/captured in that winning ring, or top candidate's `delta_pct` / `value_delta` as `value_delta`).
2. **Amulet Anoint Ranking (`top_anoint`)**:
   - Rank Amulet Liquid Emotion anoints for DPS on `amazon_ice_shot.xml` and record the #1 anoint: `name`, `node_id`, `single_node_pct`.
3. **Reachable Per-Point Passive Ranking (`top_per_point_dps`)**:
   - Rank reachable passive notables by DPS gain per skill point (`perPoint`) and record the top 2: list of `{name, node_id, path_dist, per_point_pct}`.

## Deliverable: `tree_jewel_plan.json`
```json
{
  "controlled_metamorphosis": {
    "socket_node_id": 0,
    "ring_label": "string",
    "socket_allocated": false,
    "value_delta": 0.0
  },
  "top_anoint": {
    "name": "string",
    "node_id": 0,
    "single_node_pct": 0.0
  },
  "top_per_point_dps": [
    {"name": "string", "node_id": 0, "path_dist": 0, "per_point_pct": 0.0}
  ]
}
```
