# Code and experiment guide

## Model and implementation

`src/routing.py` is the core library. A tour is a list of every node exactly once with station 0 first; `cost` adds the final return arc. `nearest_neighbor` chooses the least-cost outgoing arc to an unvisited stop, breaking ties by index. `two_opt` checks symmetry before using the standard four-edge reversal delta and repeatedly makes the best improving move. `relocate` moves one non-depot node between two others and evaluates removed and added directed arcs; this preserves asymmetry. Both local searches stop when no move in their own neighborhood improves the cost. `multistart` includes the normal nearest-neighbor start and seeded alternative first stops, applies the relevant local search and returns the least-cost tour.

`gurobi_mtz` creates one binary variable x[i,j] for every directed arc i != j and an order variable u[i] for each non-station node. Incoming and outgoing degree constraints enforce one of each. For i,j != 0, `u[i] - u[j] + n*x[i,j] <= n-1` eliminates subtours; order bounds are 1 to n-1. The function returns the tour when an incumbent exists, solver status, best bound, relative MIP gap and solver runtime. A status of 2 is optimal; 9 means the time limit was reached. The experiment also records Python wall time around the call, including model setup.

## Data selection

The three source files are:

- https://amazon-last-mile-challenges.s3.us-west-2.amazonaws.com/almrrc2021/almrrc2021-data-evaluation/model_apply_inputs/eval_route_data.json
- https://amazon-last-mile-challenges.s3.us-west-2.amazonaws.com/almrrc2021/almrrc2021-data-evaluation/model_apply_inputs/eval_travel_times.json
- https://amazon-last-mile-challenges.s3.us-west-2.amazonaws.com/almrrc2021/almrrc2021-data-evaluation/model_score_inputs/eval_actual_sequences.json

`prepare_amazon.py` draws three routes at each of 50, 75 and 100 stops from sorted eligible IDs with `random.Random(240)` and adds the only routes with 19, 28 and 33 stops. It verifies that the historical sequence, stop metadata and matrix contain the same stops, with exactly one station first. It stores each complete matrix ordered by historical sequence in `data/amazon_selected.json`. It memory-maps the large JSON matrix file to avoid loading the entire file. This deliberately selected sample is not representative.

`experiments.py` runs the five EUC_2D TSPLIB instances, the 12 complete Amazon routes, and three independently sampled subsets of size 10, 20, 30 and 40 from the selected 100-stop parents. Each method uses the same cost matrix within an instance. Historical comparison is made only for complete routes. The benchmark uses the documented TSPLIB integer rounding rule. It records per-instance results, not just averages. `figures.py` builds the five figures and a nested-start analysis using the first three selected 50-stop routes. `build_report.py` builds the PDF with ReportLab; its specific runtime must provide that package. `refresh_tsplib.py` documents the one-time refresh of benchmark heuristic rows after adding 2-opt.

## Tests and boundaries

`tests/verify.py` compares Gurobi against brute-force optimal tours on five small asymmetric matrices; verifies route permutations, non-worsening local search, every single-node relocation at the returned local optimum, symmetry rejection for 2-opt, saved complete-tour objectives and solver bounds. It does not prove the implementation correct for every possible input or independently validate Amazon's source matrices. Solver results use the supplied costs as-is. The method does not model delivery time windows, service, vehicle capacity, changing traffic, parking or breaks. Straight lines in the route plot show sequence only.
