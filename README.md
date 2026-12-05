# Optimizing Last-Mile Delivery Routes

IEOR 240 final project: a reproducible comparison of a directed traveling salesman MILP, nearest neighbor, local search, and multi-start local search. The project contains a four-page report with a technical appendix, a nine-slide presentation with speaker notes, a separate speaking script, source code, selected data, results, and figures. The team must confirm that the beyond-class method satisfies the instructor's course-coverage requirement and record a 5–10 minute video before submission.

## Start here

- `report/final_report.pdf`: report and core-code appendix. Replace the video-link placeholder at the top before submission.
- `report/presentation.pptx`: editable slides and speaker notes.
- `report/presentation_script.md`: full script for each slide.
- `report/final_summary.md`: results and interpretation of every figure.
- `CODE_GUIDE.md`: explanation of code and experiment design.
- `results/experiments.csv`: objectives, observed runtimes, bounds, status and gaps.
- `figures/`: five study figures and an illustrative cover.

## Reproduce

Python 3.11, NumPy, Matplotlib, and gurobipy are required. A valid Gurobi license is needed for the exact solver. The reported run used Gurobi 13.0.3, one solver thread, a 10-second limit per instance, and seed 240. An academic license is subject to its own terms. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tests/verify.py
python src/experiments.py
python src/figures.py
```

`experiments.py` overwrites `results/experiments.json`, `results/experiments.csv`, and `results/environment.json`. Runtimes and time-limited solver incumbents can differ across machines and runs. `figures.py` overwrites the figures and restart results. Report text and the presentation contain this run's results and must be updated if rerunning changes them. The TSPLIB heuristic rows in the delivered results were refreshed after the initial run to use the promised symmetric 2-opt; the exact and Amazon rows were retained. `src/refresh_tsplib.py` documents that refresh. A fresh execution of `experiments.py` runs the current methods together.

The curated Amazon subset and five TSPLIB instance files are included for reproducibility. To recreate the subset, download the three Amazon evaluation files listed in `CODE_GUIDE.md` into a folder and run `python src/prepare_amazon.py PATH_TO_FOLDER`. The original travel-time file is approximately 843 MB; it is not included. The selector uses seed 240, checks stop sets and depot order, and saves complete routes in historical order. The first index is the station and the last arc returns to it. Each subset is sampled independently from three selected 100-stop routes using seed 240.

## Data, licenses and sources

- Amazon Last Mile Routing Research Challenge Dataset, accessed December 4, 2026: https://registry.opendata.aws/amazon-last-mile-challenges/ . The data are licensed under Creative Commons Attribution-NonCommercial 4.0: https://creativecommons.org/licenses/by-nc/4.0/ . Selected data remain subject to that license; this project is for non-commercial research. Cite Merchán et al., “2021 Amazon Last Mile Routing Research Challenge: Data Set,” Transportation Science, 2022, DOI: 10.1287/trsc.2022.1173.
- TSPLIB, G. Reinelt: https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/ . Instance files obtained from https://github.com/mastqe/tsplib . TSPLIB EUC_2D distances use nearest-integer rounding, not unrounded Euclidean distances.
- Gurobi documentation: https://docs.gurobi.com/ . The Gurobi solver is separate proprietary software and is not distributed here.
- The cover illustration was generated with OpenAI's built-in image generation tool. Prompt: “Create a wide editorial illustration for an academic presentation about optimizing last-mile delivery routes. Show a small unbranded delivery van on a simplified city street grid, with several subtle route lines converging efficiently toward delivery stops. Restrained navy, teal, and warm cream palette. Clean, professional, slightly textured illustration. Keep left third visually quiet for a title. No text, labels, numbers, logos, or watermarks.” The illustration is conceptual and does not depict an actual route.

## Interpretation

The Amazon comparison measures the travel-time objective under a simplified closed-tour model. It omits service time, time windows, capacity, dynamic traffic, driver breaks and other operational constraints. Coordinates are obfuscated. The 12 selected routes are not representative of all routes. A time-limited Gurobi incumbent is feasible but is not necessarily optimal. Bounds and status are preserved separately. Timing observations are single runs, not statistical estimates.
