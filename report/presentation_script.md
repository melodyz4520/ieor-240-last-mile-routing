# Presentation script

Estimated delivery time: 7–9 minutes. Divide the slides among the four team members as appropriate. The script describes the results actually computed in this project. Review it together and speak in your own words.

## Slide 1 — Optimizing last-mile delivery routes

Hello everyone. Our project studies how to choose a delivery route that visits a set of stops and returns to a station. We compare a mixed-integer optimization model with faster construction and local-search methods. We evaluate them on standard benchmark instances and on selected historical Amazon delivery routes. Our main question is how much solution quality changes as we spend more computation time. We will also explain why a lower value in our model should not be interpreted as proof that a real delivery operation would improve.

## Slide 2 — The question and the data

We model a single vehicle with a fixed station. The vehicle must visit every selected stop exactly once and return to the station. Our cost is the sum of the supplied travel times between consecutive stops. The Amazon matrices can be asymmetric, so traveling from A to B may have a different cost from traveling from B to A. We selected twelve complete historical routes: three each at 50, 75, and 100 stops, plus three smaller routes. We also sampled subsets for scalability and used five TSPLIB instances with known optimal values. The selected Amazon routes are a small study sample, not a representative sample of the entire dataset.

## Slide 3 — Model and algorithms

Our exact model uses a binary variable for each directed arc. The objective minimizes total travel cost. Each node has exactly one incoming and one outgoing arc. Those constraints alone allow disconnected cycles, so we add Miller–Tucker–Zemlin order constraints to eliminate subtours. Gurobi solves this model with one thread and a ten-second limit. We record the best feasible solution, its lower bound and termination status. For a fast baseline, nearest neighbor repeatedly chooses the cheapest unvisited next stop. For symmetric TSPLIB costs, 2-opt reverses a segment when it improves the tour. For directed Amazon costs, we instead relocate a single stop, evaluating the directed arcs. Finally, multi-start runs local search from ten initial tours and returns the best. The team must confirm that the local-search variation satisfies the course's beyond-class requirement.

## Slide 4 — Benchmark solution quality

This chart compares each heuristic with the known optimum for five TSPLIB instances. Lower bars are better. Across these five instances, the median gap is about 20 percent for nearest neighbor, 4 percent for a single 2-opt search, and 1.5 percent for ten-start search. Every multi-start result is at least as good as its single-start 2-opt result because the first start is included in the set. The solver proved optimality for three instances within ten seconds. It timed out on the other two, so its feasible solution should not be called optimal even though TSPLIB supplies the separate known optimal value.

## Slide 5 — Historical route comparison

Here each group represents one complete Amazon route. The horizontal axis identifies the number of stops and sample index; positive values indicate a lower modeled travel time than the historical sequence. Nearest neighbor performs worse than the historical route on several instances. Multi-start improves the modeled travel-time objective for all twelve selected routes. Its median improvement is about 9 percent, with a range from about 2 to 24 percent. This is a small purposive sample, and the comparison does not account for the operational constraints that may have influenced a driver's actual sequence.

## Slide 6 — One route in more detail

This figure compares the historical order and the multi-start order for one 50-stop route. The modeled travel time falls from about 131 minutes to 122 minutes. The large panels zoom in on the delivery area. The small insets show the full sequence, with the depot marked by a star. The lines connect stops in order; they are not road paths. The cost comes from the supplied directed matrix, including the trip back to the depot. This example makes the comparison concrete but does not by itself establish typical performance.

## Slide 7 — Computation time and scale

This chart shows median wall time for the three selected complete routes at each of 50, 75 and 100 stops. Ten-start local search takes more time than a single local search because it repeats the search from different starting points. Gurobi had a ten-second limit per instance. A run stopped at that limit does not show how long a proof of optimality would require. Across all twelve complete routes, Gurobi proved five optima and timed out on seven. It did not receive a heuristic warm start, so a time-limited incumbent can be worse than our heuristic tour. These are single-run measurements and depend on the hardware and settings.

## Slide 8 — What do additional starts buy?

For the three 50-stop routes, we tested one, two, five, and ten initial tours. The starts are nested and use a fixed random seed. The plotted value is improvement over the corresponding historical sequence. Adding starts cannot worsen the best result, but it does not always improve it. For one route the curve is nearly flat, while the other two gain more from additional starts. This shows the practical trade-off: more starts can escape a poor local optimum, but they also consume more computation time.

## Slide 9 — Conclusions and next steps

The experiments show that local search substantially improved the simple nearest-neighbor baseline in this sample, while multi-start provided further gains on many instances. Exact optimization supplied certificates when it finished, and useful bounds when it did not. The comparison has important limits: the model omits time windows, service times, capacity, driver breaks, changing traffic and other operational constraints. We would next test a broader sample, repeat timings, compare solver time limits and warm starts, and incorporate those constraints. Thank you. We welcome questions about the formulation, experiments, or interpretation.
