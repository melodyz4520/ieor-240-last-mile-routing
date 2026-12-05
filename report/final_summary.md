# Final summary and figure explanations

## Findings

The study compared nearest neighbor, local search, ten-start local search and a Gurobi MTZ mixed-integer model. On the five TSPLIB instances, the median gaps to known optimal values were 19.95% for nearest neighbor, 3.98% for 2-opt and 1.48% for ten-start 2-opt. Gurobi proved three of the five optimal within its 10-second limit; two runs timed out. A feasible time-limited result is not an optimality certificate.

On 12 selected complete Amazon routes, ten-start directed relocate reduced the modeled travel-time objective relative to the historical sequence by a median 8.98%, ranging from 2.31% to 23.75%. This is a result for these selected routes under a fixed-matrix, single-vehicle TSP model. It is not a claim about actual delivery time or all Amazon routes. Gurobi proved five complete-route optima and timed out on seven. Its median observed wall time was 10.03 seconds, compared with 0.27 seconds for ten-start search. These are single-run timings and depend on hardware and settings; Gurobi was not warm-started with a heuristic tour.

## Figures

1. **Benchmark gap** (`figures/benchmark_gap.png`): Each group is a TSPLIB instance and each bar is the percentage gap from its known optimum. Lower is better. The local-search bars are below nearest neighbor on all five instances. The metric is distance, not travel time.
2. **Runtime scaling** (`figures/runtime_scaling.png`): Each point is the median wall time of three Amazon instances at that size. The vertical axis is logarithmic. The solver's 10-second cap censors some values; the flat portion is not a scaling law. Sizes 10–40 are sampled subsets, while 50, 75 and 100 are complete routes.
3. **Historical comparison** (`figures/historical_comparison.png`): Bars show percentage reduction in modeled travel time relative to each complete historical sequence. Negative values mean a method is worse under the model. The labels combine stop count and sample index. Nearest neighbor is sometimes worse than history; ten-start is better on these 12 selected cases.
4. **Route comparison** (`figures/route_comparison.png`): A selected 50-stop route compares the historical and ten-start visit orders. Matrix costs are 130.9 and 122.4 minutes respectively. Main panels enlarge the delivery area; insets include the station. Straight lines are schematic connections, not actual roads.
5. **Restart effect** (`figures/restart_effect.png`): The three curves use nested sets of 1, 2, 5 and 10 starts on the three selected 50-stop routes. Best-of-k quality cannot worsen when starts are added. Improvements vary and the additional searches cost time; `results/restarts.json` records the individual runs.

## Limitations and next steps

Historical routes may account for time windows, service, capacity, traffic, parking and other factors omitted from the model. The source coordinates are obfuscated and the cost matrices are fixed. The sample is small and purposive, with one timing per configuration. Next steps are broader sampling, repeated timings, sensitivity to solver limits and heuristic warm starts, and operational constraints. Confirm with the course material that the chosen local-search variation is beyond class coverage, record the required video, and replace the placeholder link at the top of the report.
