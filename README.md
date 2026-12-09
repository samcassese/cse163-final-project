# Moneyball: MLB Player Net Value

CSE 163 Autumn 2026 final project by Sam Cassese and Reilly Ullman.

We use 2026 MLB player stats, player salaries, and team payrolls to find
which players are most overpaid or underpaid, which teams get the most wins
by their payroll, and how salary is distributed across positions.

## Downloads and installations

You need Python 3 and these libraries:

- pandas
- numpy
- matplotlib
- seaborn

Install them with:

```
pip install pandas numpy matplotlib seaborn
```

## Data

All raw and cleaned data files are in `datasets/`:

| File | What it is | Source |
|---|---|---|
| `mlb-player-stats-Batters.csv` | 2026 regular-season batting stats | [RotoWire](https://www.rotowire.com/baseball/stats.php?id=kinerra01) |
| `mlb-player-stats-Pitchers.csv` | 2026 regular-season pitching stats | [RotoWire](https://www.rotowire.com/baseball/stats.php?id=kinerra01) |
| `mlb_2026_cap_total.csv` | 2026 salary (cap total) for every player | [Spotrac](https://www.spotrac.com/mlb/rankings/player/_/year/2026/sort/cap_total) |
| `team_payroll.csv` | Each team's 2026 payroll, 2025 payroll, and record | [The Baseball Cube](https://www.thebaseballcube.com/content/payroll_year/2026/) |
| `batters_with_salary.csv` | Batting stats merged with salary (created by `merge_stats_salary.py`) | |
| `pitchers_with_salary.csv` | Pitching stats merged with salary (created by `merge_stats_salary.py`) | |

`visualizations/` contains copies of the three cleaned CSVs, so
`data_vis.py` can read them from its own folder.

## Files

- **`code/merge_stats_salary.py`**: Merges the raw RotoWire stats with the
  Spotrac salaries. It standardizes team abbreviations, matches names across
  sites (accents, "Jr.", nicknames, players who share a name, etc.), combines
  rows for players traded mid-season and recalculates their rate stats,
  converts innings pitched to real innings for calculations (`IP_decimal`), and labels
  pitchers as starters (SP) or relievers (RP). It writes
  `batters_with_salary.csv` and `pitchers_with_salary.csv`.
- **`code/test_merge_stats_salary.py`**: Tests for `merge_stats_salary.py`.
  Each test runs a function on a small DataFrame and checks the
  result with assert statements.
- **`visualizations/data_vis.py`**: Our analysis. It filters out players
  with little playing time (130 or fewer plate appearances, 81 or fewer
  innings pitched), prints the players who meet our overpaid and underpaid
  benchmarks, and saves every figure in the report as a `.png`:
  - `batters_ability_vs_salary.png`: OPS vs salary (Figure 1)
  - `pitchers_ability_vs_salary.png`: ERA vs salary (Figure 2)
  - `payroll_vs_wins.png`: team payroll vs wins (Figure 3)
  - `salary_distribution_by_pos.png`: salary by position (Figure 4)
  - `salary_distribution_by_pos_svr.png`: salary for starters vs
    relievers (Figure 5)
  - `Top 5 and bottom 5 payroll increases by team.png`: payroll changes
    from 2025 to 2026 (Figure 6)

## How to reproduce our results

Run these commands from the root folder of the repository.

**1. (Optional) Rebuild the merged datasets.** The merged CSVs are already
in `datasets/`, so you can skip this step. If you'd like to rebuild them from the raw
data:

```
cd code
python merge_stats_salary.py ../datasets/mlb-player-stats-Batters.csv ../datasets/mlb-player-stats-Pitchers.csv ../datasets/mlb_2026_cap_total.csv
cd ..
```

This saves `batters_with_salary.csv` and `pitchers_with_salary.csv` in
`code/` and prints how many players were matched to a salary (619 of 659
batters, 756 of 812 pitchers). These files will be identical to the ones in
`datasets/`.

**2. Run the tests.**

```
cd code
python test_merge_stats_salary.py
cd ..
```

It prints `All tests passed!` if every test passes.

**3. Run the analysis and make the figures.**

```
cd visualizations
python data_vis.py
```

It prints the overpaid and underpaid
players used for Question 1 and saves all six figures as `.png` files in
`visualizations/`, replacing the existing copies.
