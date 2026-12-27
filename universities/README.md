# Part C: 25 private universities scored for AI enabled campus fit

Sheet: [university_scores.csv](university_scores.csv). Raw data with a source link per value: [data.json](data.json). Scoring code: [score.py](score.py).

Part of https://github.com/AutomationArtist01/campus-doc-assistant

## The question the score answers

Not "which university is best". The top ranked private universities already have strong AI departments and need an outside partner least. The score asks: **which university has the most to gain from an AI enabled campus, and is most likely to buy one?**

Coding Pro's own AI campus page sells placement assistance, an AI career coach and "Improved NAAC and NIRF Rankings". So the features measure placement pain, ranking pressure, size and buying behaviour.

## Features

All placement numbers are for B.Tech (UG 4 year engineering), 2023-24 batch, from each university's NIRF 2025 data submission unless the caveat column says otherwise.

| Feature | Weight | Public data used | Why it matters |
|---|---|---|---|
| Cohort size | 30 | B.Tech students graduating per year (log scale) | Size of the deal and of the result. Log scale so one huge campus does not drown the rest. |
| Unplaced share | 25 | (graduating - placed - higher studies) / graduating | The students who left with neither a job nor a seat. This is the pain that AI interviews and job preparation address. Students who chose higher studies are not counted as unplaced. |
| Salary headroom | 15 | Median B.Tech salary; lower scores higher | A campus at 4 LPA can show a visible jump. One at 9 LPA cannot. |
| Proven buyer | 10 | An outside company is named on the university's own AI programme page | They have already paid a partner for AI curriculum once. It can also mean an incumbent to displace; see limits. |
| Ranking pressure | 10 | NIRF 2025 Engineering band: 101 to 200 scores 1.0, 51 to 100 scores 0.75, beyond 200 scores 0.6, not ranked 0.5, top 50 scores 0.25 | Mid-table universities are fighting to climb and budget for it. |
| Young institution | 10 | University status in 2008 or later scores 1.0, earlier 0.5 | Fewer legacy systems and committees to get through. |

**Confidence discount.** Five universities have placement numbers that come only from an aggregator's copy of the NIRF file (KIIT, Manipal Jaipur, Galgotias, Sathyabama, Amrita). Their placement and salary points count half, and the sheet marks them `low`. I would not put a number I could not check in front of a Vice Chancellor.

## Why the top five are at the top

| # | University | Score | What puts it here |
|---|---|---|---|
| 1 | Chitkara University, Punjab | 73.8 | 1,999 B.Tech graduates, of whom 598 were placed and 402 went to higher studies. That leaves half the batch (50.0%) with neither. Already runs an AI programme with Microsoft, NIRF Engineering rank 89, university since 2010. Big batch, big gap, known buyer. |
| 2 | Shoolini University | 65.7 | Highest need in the list: 52.0% unplaced and a 4.0 LPA median. Named AI partners, band 101 to 150. It scores zero on size (244 graduates, the smallest batch), so this is a pilot campus, not a volume deal. |
| 3 | GLA University | 63.3 | 1,200 graduates, 23.5% unplaced, 6.0 LPA median, Microsoft partnered B.Tech, band 151 to 200. No single extreme number; it scores on every feature. |
| 4 | Vel Tech | 62.2 | 1,596 graduates, 30.4% unplaced and the joint lowest median (4.0 LPA). No AI partner found on its site, so the seat is open. |
| 5 | Hindustan Institute of Technology and Science | 58.0 | Placement is already decent (6.3% unplaced), so it is here on salary headroom (4.65 LPA), an IBM partnered programme, band 101 to 150, and being young. The pitch here is salary, not placement. |

The other end of the list makes the same point. Amity Noida, Amrita, UPES, Jain and KL sit at the bottom: strong placement, higher salaries, top 50 ranks. They are fine universities and weak prospects.

## Limits, stated plainly

1. **25 scored out of a pool of 30.** Marwadi, Bennett, MIT-WPU, Nirma and GITAM were left out because their NIRF placement file or rank could not be read from a public page. They are not bad fits; they are unscored.
2. **The pool of 30 was chosen by hand**: private and deemed private universities with large engineering schools. It is not a census of all private universities in India.
3. **NIRF 2025 is the edition used.** NIRF's own site blocked automated reads, so numbers come from the NIRF file each university publishes on its own website. Five universities only publish their NIRF 2026 submission; the 2023-24 row was taken from that so the year matches.
4. **Self-reported data.** NIRF placement figures are submitted by the universities. Chandigarh University's file shows placed plus higher studies equal to the whole batch, giving exactly 0% unplaced.
5. **"Proven buyer" cuts both ways.** A Microsoft or IBM tie-up shows willingness to pay and also a relationship to work around. "None found" means none on the page that was opened, not that none exists.
6. **Weights are my judgment**, not fitted to sales data. With real won and lost deals I would fit them. The script makes it a one line change to try other weights.

The `caveat` column in the sheet carries the note for every row where a number is less than solid.
