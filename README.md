# Task 4: Difference-in-Differences Programme Evaluation

> **For your certificate you only need the steps in START-HERE.md.** This file describes the full version. It is optional.

Torodo Internship · Data Science · Task 4 · Level: Capstone · about 31 hours

## The situation

Dhoopkiran Mini-Grids (fictional) runs solar mini-grids in 60 villages. In March 2026 it started an appliance-finance programme in 18 of them. Customers could buy a flour mill, a shop fridge, a sewing machine or a chaff cutter on interest-free instalments. Each village also got a paid local helper, a demonstration camp and a shared flour mill. The aim was for customers to earn more from their electricity and for the mini-grids to sell more of the solar power they already produce.

Now the board must decide what to do in 2027. It has heard two claims, and both numbers are arithmetically correct:

- The accounts team says electricity sold in programme villages **fell** after the programme started.
- The programme officer says programme villages buy **far more** electricity than other villages.

Neither claim answers the real question: *how much electricity would these villages have used without the programme?* The villages were not picked at random. Seasons changed, the tariff changed, a storm shut some grids down and one village grid was joined to another.

Your job is to estimate the programme's effect honestly, using **difference-in-differences** and an **event study** on 86 weeks of village data. Then turn the answer into rupees and a recommendation the board can act on.

## What's in the kit

| File | What it is |
| --- | --- |
| `village_weekly_kwh.csv` | One row per village per week, 7 Apr 2025 to 23 Nov 2026. Columns: `village_id`, `week_start` (Monday), `metering_days` (days covered by that week's meter readings), `active_connections` (connections that used electricity that week), `kwh_sold` (total for the week), `evening_share_pct` (share of the week's kWh used between 6 pm and 10 pm). About 5,100 rows. |
| `villages.csv` | The 60 villages: `village_name`, `block`, `connections_2025`, `distance_to_block_town_km`, `commercial_share` (share of connections that are shops or workshops), `application_status` (programme, waitlisted or not_applied), `applied_on`, `planned_start`. |
| `programme_note.md` | The programme officer's note: how villages were chosen, what they got, and the real start dates. |
| `field_log.md` | The billing office's log of events that affect the data. |
| `programme_costs.csv` | What the programme costs per village, in year 1 and in later years. |
| `board_brief.md` | The two claims, the four questions the board wants answered, and the money figures to use. |
| `estimates_template.csv` | The table of estimates you must fill in. Keep the method names. |

The data came out of two billing systems and a stormy week. Check everything.

## Steps

1. **Read first.** Read `board_brief.md`, `programme_note.md` and `field_log.md`. Before touching the data, list every reason the two claims could be wrong. Put this list at the top of your memo draft.
2. **Clean and build the panel.** One row per village per week. Log every fix in `cleaning_log.md` with row counts. Pay special attention to: date formats, repeated rows, weeks when a grid was switched off, a village grid that was joined to another (combine the two villages over the whole period), any value that is clearly a typing error, weeks with fewer metering days, and which villages really started when.
3. **Choose the outcome.** We suggest the log of kWh per active connection per 7 metering days: log(kwh_sold ÷ active_connections ÷ metering_days × 7). Explain in one paragraph why this is better than total kWh.
4. **Reproduce the two claims.** Show that each number is right, then show with a chart why each one misleads.
5. **Look before you model.** Plot the average outcome by week for programme villages and for the other villages, with the start dates marked. Do the two lines move together before March 2026?
6. **Estimate the effect.**
   - a. A 2×2 difference-in-differences by hand from group means. State your windows.
   - b. A two-way fixed-effects regression: outcome on a "programme village and week after its own start" dummy, plus village and week fixed effects. Cluster standard errors by village (for example `statsmodels` OLS with `cov_type="cluster"`).
   - c. An event study: dummies for weeks relative to each village's own start (for example −26 to +37, with the ends grouped), week −1 as the reference, village and week fixed effects. Plot the coefficients with 95% intervals.
7. **Try to break your result.**
   - A placebo: pretend the programme started on 1 Sep 2025 and use only weeks before 2 Mar 2026.
   - Drop the three villages where the programme's dealer also started selling.
   - Use only the 4 waitlisted villages as the comparison group. What happens to the interval, and why?
   - A permutation test: give the "programme" label to 18 random villages (14 starting in March, 4 in May) at least 300 times and see where your real estimate falls.
8. **Turn it into money.** Convert your estimate into extra kWh per programme village per week and per year. Compare the company's margin on that electricity with the programme cost in year 1 and in later years. Work out the customers' net gain and the company's cost per extra kWh. Use the ends of your interval to give a range, not just one number.
9. **Write the decision memo.** `decision_memo.md`, at most two pages. Answer the board's four questions in order with numbers. Say plainly what each of the two claims got wrong. Recommend what to do in 2027, and propose how the next round could be measured more fairly (for example, by randomising which waiting villages start first).
10. **Make it rerunnable.** Someone else should be able to clone your repository and get the same numbers.

## Deliverables

One public GitHub repository containing:

- `README.md`: what the project is and how to rerun it in five steps or fewer
- `requirements.txt`
- `data/`: the kit files you used, unchanged
- your notebook(s) or scripts, run top to bottom with outputs visible
- `cleaning_log.md`
- `outputs/estimates.csv`: `estimates_template.csv` filled in
- `outputs/raw_trends.png` and `outputs/event_study.png`
- `decision_memo.md`

## Also part of this project: Fresh start

Copy your repository into an empty folder or a new Colab session, follow only the README, and repair everything that stops you. Write down the time it took.

- **Hand in:** fresh_start.md: what stopped you, what you changed and how long the run takes
- **Your reviewer checks:** The work runs from nothing with at most five steps, and the note names at least one thing that was missing.

## Also part of this project: Internship report and slides

Write your internship report (1,200 to 1,800 words) and 6 to 8 slides about all your projects so far. Follow internship_report_guide.md: for each project say what was asked, what you did, the result with real numbers, what went wrong and what you learned. Practise the talk twice, and answer the five viva questions of the guide in writing. Many colleges grade an internship on these three things.

- **Hand in:** internship_report (PDF or .md), slides (PDF) and viva_answers.md, in the same place as the rest of your work
- **Your reviewer checks:** The internship report has a section for each project with real numbers and an honest account of what went wrong, the slides fit a five-minute talk, and the viva answers are in your own words.

## How to submit

Open the repository in a private or incognito window to make sure it is public. Paste the repository link into the Task 4 box on your Torodo dashboard. A person reviews every submission within 24 hours. If something needs fixing, you'll get specific notes and can resubmit.

## Acceptance criteria

Your reviewer will check:

1. The repository is public, the README explains how to rerun it, `requirements.txt` is there, and notebook outputs are visible.
2. `outputs/estimates.csv` has every template row filled in, with 95% intervals where they make sense.
3. The main fixed-effects estimate uses the real start dates, is positive, and is close to the reviewer's reference range, with village-clustered or permutation-based uncertainty.
4. Both board claims are reproduced and their flaws explained: the season for the before-and-after claim, and the pre-existing size gap for the comparison claim.
5. `event_study.png` has labelled axes, week −1 marked as the reference and 95% intervals. The pre-programme weeks sit near zero, and the effect appears only after the appliances had time to arrive and be used.
6. `cleaning_log.md` covers at least five of the data problems, with row counts.
7. `decision_memo.md` is two pages or less and answers all four questions with numbers (%, kWh, rupees, cost per extra kWh). It makes a clear 2027 recommendation and gives a plan for measuring the next round.

## Self-check before you submit

- Why did electricity sales fall in programme villages after March, even if the programme worked?
- What would your estimate be if you had ignored the four late villages? Why is it different?
- Do the programme and comparison villages move together before the programme? How do you know?
- Does your placebo estimate sit near zero?
- Is the programme worth it for the company in year 1? In year 2? For customers?
- Could a board member read your memo in five minutes and know what to decide?

## Tools

Free tools only: Python 3 with pandas, NumPy, matplotlib and statsmodels, in Jupyter or Google Colab, plus Git and a free GitHub account. R with `fixest` is fine too if you prefer it.

---

Data notice: all data is synthetic and created for Torodo. Dhoopkiran Mini-Grids, its villages, programme, customers, people and money figures are fictional.
