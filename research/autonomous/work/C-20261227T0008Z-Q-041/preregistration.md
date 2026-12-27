# Preregistration: C-20261227T0008Z-Q-041 (NOT blind; committed before the analysis script is written)

Question: was the 2026 fall in FBS drives per game accompanied by longer drives (plays per drive) or slower play
(seconds per drive play), compared with 2016-2024 regular seasons?

Disclosure: before this file was written, a feasibility check printed per-season league values for 2016-2024 and
2026 of: share of rows with the known drive_plays defect (drive_plays > 1.2 x plays: 22-29% per season), drive_plays
per drive on clean rows, drive_secs per drive on clean rows, off.plays per drive on all rows, and drive_secs per drive
play on clean rows. The outcome values were therefore seen. The rules below are fixed now, but the cycle is labelled
not blind and its confidence is capped at low.

Data: research/v8/team-games/{2016..2024,2026}.json.gz, regular season, FBS vs FBS rows with drives > 0; 2025 never
opened; postseason excluded.
Measures: (A) plays per drive = sum off.plays / sum off.drives, all rows (off.plays excludes garbage time, drives do
not, so A is biased low but consistently across seasons); (B) drive_plays per drive on rows without the defect;
(T) drive_secs per drive play on rows without the defect.
Validity check for T (fixed now): T is usable only if drive_secs per drive on clean rows stays within +/-15% of its
2016-2024 median in every 2016-2024 season. If not, the time question is recorded as not measurable.
Verdict (H: 2026 drives were longer): supported if both A and B are above their 2016-2024 maximum; contradicted if both
are at or below their 2016-2024 median; inconclusive otherwise. The time component is reported separately and does not
enter the verdict if T fails validity.
Uncertainty: bootstrap over 2026 games, 2,000 reps, seed 20261227.
