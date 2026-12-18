# Two-minute live demo

## Live run

1. Open a terminal in the project folder.
2. Enter `python -m peptide_dp.main --file peptide_dp/data/clean.json --delta 0.1 --algo clean`.
3. Point out the printed `M` table and the edge log. The expected candidate list includes `ACD`.
4. Run `python -m peptide_dp.main --gui`.
5. In the window, leave the clean sample selected and choose **Run**. Point out the graph, table, candidate, and step log.
6. Select `noisy.json` and run the scored option. It should include `ACD`; the clean option does not recover a candidate for this noisy example.
7. Click **Next step** and **Previous step** to show the logged DP updates.

## Fallback

If tkinter or the display is unavailable, use the terminal commands above and open `deliverables/presentation.pdf` at the graph, DP table, and results slides. Ready-to-show PNG screenshots are in `deliverables/fallback_screenshots/`. `python -m peptide_dp.run_all_checks` reproduces the case summary. The GUI is optional for the core demonstration.

## Likely instructor questions

1. **Why exactly one of x_j and y_j?** Each observed peak has two possible prefix/suffix interpretations; the feasible path chooses one interpretation for each peak.
2. **Why does the paper use dynamic programming?** Partial left/right paths overlap. The table stores whether a partial combination works, so it need not be rediscovered.
3. **Why is the clean table O(|V|²)?** It has O(k²) cells and each of the four updates takes constant time; |V|=2k+2.
4. **What if more than one path fits?** Each path is a candidate reconstruction; the spectrum alone may not distinguish them. The paper can enumerate all feasible solutions.
5. **Why not brute force?** The number of possible paths can grow exponentially with peak count. DP reuses partial results.
6. **Can mass distinguish I and L?** No. Their monoisotopic residue masses are equal, so additional evidence is needed.
7. **What does the scored method do with noise?** It maximizes a sum of edge scores while allowing a peak pair to be omitted. The score encodes which edges are more plausible.
8. **Does this implementation reproduce the paper's guarantees?** `M` follows the paper's four updates and `Q` follows its scored recurrence; the all-path clean backtracker is a teaching DFS, so its enumeration time can grow with the number of solutions. The paper's linear optimized clean algorithm is not implemented.
