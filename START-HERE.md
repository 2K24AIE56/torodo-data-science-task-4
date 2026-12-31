# Start here: Task 4, Difference-in-Differences Programme Evaluation

This is all you need for your certificate. `README.md` describes the full version. It is optional, for those who want to do more.

## Steps

1. **Read the question.** Read board_brief.md. The board says a programme saved electricity. Write down one other reason why use could have dropped.
2. **Open the data.** Load village_weekly_kwh.csv and villages.csv in Google Colab or Google Sheets. Remove rows that appear twice.
3. **Make weeks comparable.** Divide kwh_sold by active_connections and by metering_days. Now big and small villages can be compared.
4. **Make two groups.** Villages with the programme (see application_status) and villages without it. Draw the weekly average of both groups in one line chart.
5. **Before and after.** Work out four averages: each group before and after the start of the programme.
6. **Take the difference twice.** Subtract before from after in each group. Then subtract the change of the villages without the programme from the change of the villages with it. This is the effect.
7. **Test your result.** Do the same with a false start date six months earlier. The effect should be close to 0. Is it?
8. **Write to the board.** In 8 to 12 sentences: what did the programme really change, and how sure are you?

## What you submit

- One link to your notebook or sheet with the chart, the four averages and both effects
- Your message to the board, in the same place

Write this title at the top of your work: **Task 4: Difference-in-Differences Programme Evaluation**

Paste one link that opens without signing in into Task 4 on your Torodo dashboard. More links go into the note for your reviewer.

## What your reviewer looks for

- Use is compared for each connection and day.
- The four averages and the effect are worked out step by step.
- The false start date is tested.
- The message says how sure you are.
