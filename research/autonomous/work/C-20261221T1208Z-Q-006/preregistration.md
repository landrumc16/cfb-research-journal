# C-20261221T1208Z-Q-006 preregistration (committed and pushed before any result is read; commit time is authoritative)

Question (Q-006): how did the preserved pregame assessments for the 2026 CFP first-round games compare with the
results, and what explains the largest discrepancies?

Preserved assessments (evaluated, never refitted; R-POST evaluation-only use): production
docs/knowledge/matchup/2026-12-13-cfp-first-round-pregame.md, committed 2026-12-13 17:08 UTC (8a6ad600), before the
first kickoff (2026-12-19 01:00 UTC). Its incumbent forecasts (workbook_2026_baseline, ratings of 2026-12-13):
 - Texas Tech at Miami (FL): Miami 70.7%, by 6.9
 - Indiana at BYU: BYU 51.6%, by 0.5
 - Iowa at Tennessee: Tennessee 72.2%, by 7.5
 - Boise State at Texas: Texas 93.2%, by 20.5
Its own pre-stated checks (Part 3) and 80% range (+/-21 points) are used as written.

Results: no retained repository data holds these games (the overlay's postseason file was retrieved 2026-12-15).
Final scores will be read from official pages only (collegefootballplayoff.com, NCAA, conference or approved hosts),
each confirmed on at least one official page, recorded with URL and access date. Nothing else from the pages is used.

Evaluation (descriptive; four games):
 - winner correct (yes/no); margin error = actual home margin - forecast home margin; inside the 80% range
   (|error| <= 21) (yes/no);
 - Brier score of the four win probabilities;
 - the game with the largest |error|; the pre-stated markers for each game are recorded as unknown [U] unless an
   official box score read in this cycle gives them (no box data is retained).
Verdict mapping (H: "the preserved assessments were calibrated for these games"):
 - supported    : at least 3 of 4 inside the 80% range AND Brier <= 0.25
 - contradicted : at most 1 of 4 inside the 80% range OR Brier > 0.35
 - mixed        : otherwise
 - suspended    : if official final scores for all four games cannot be read within the web allowance.
Four games cannot establish calibration; the verdict is about these games only.
