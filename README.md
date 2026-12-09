# shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ngadukun/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ngadukun/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast stdlib-only Python 3.13 solver for single-source shortest path queries on large sparse directed graphs with non-negative integer edge weights. It reads one case from standard input, runs one Dijkstra per distinct query source (grouping queries by source and stopping each run as soon as all of that source's targets are settled), and prints one exact answer per query.

## Input format

```
N M Q
u v w        (M lines: directed edge from u to v with weight w)
s t          (Q lines: query — shortest distance from s to t)
```

Nodes are numbered from 1 to N. Edge weights are non-negative integers. Multiple edges and self-loops are allowed.

## Output format

One line per query, in query order: the exact minimum total weight from `s` to `t`, or `-1` when `t` is unreachable from `s`.

## Example

Input:

```
4 5 3
1 2 1
2 3 2
1 3 5
3 4 1
2 4 10
1 4
1 3
4 1
```

Output:

```
4
3
-1
```

## Run it

```sh
python3 main.py < input.txt > output.txt
```

The program reads the whole case from stdin and writes the answers to stdout. If a file named `/input` exists, it is read instead and the answers are written to `/output`.

## How it is fast

- The entire input is read once as bytes and parsed with a single C-speed `map(int, ...)` pass.
- Queries are grouped by source, so each distinct source costs exactly one Dijkstra run.
- Each run stops early once all of its targets are settled, and only the nodes actually reached are reset afterwards (no O(N) sweep per source).
- Hot loops keep `heappush`/`heappop` and the distance array in locals and avoid per-edge function calls.

---

<sub>Entered on [make.fun](https://make.fun/?ref=76a09jb0&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
