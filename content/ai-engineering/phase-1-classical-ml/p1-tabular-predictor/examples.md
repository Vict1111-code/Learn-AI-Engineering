# Example: a report and a model card from another project

This is what "one page, answer first" looks like. It comes from a **different, invented** case (late parcels), so you can see the shape without copying the content. All its numbers are made up for illustration.

## The report

> **Recommendation.** Call the 80 customers with the highest risk of a late parcel each morning. We expect about 52 of those parcels to be late, against 41 with the current rule ("everything over 300 km").
>
> **How sure are we?** Over the last two months, which the model had never seen, it found between 6 and 16 more late parcels per day than the rule. It was better in 8 weeks out of 9.
>
> **What drives the risk.** Rain at the destination, a driver's first month, and parcels accepted after 4 p.m. Distance matters less than we thought.
>
> **Where it fails.** In Enugu, which opened in October, it is no better than guessing. Keep the old rule there until January.
>
> **What we found in the data.** Two depots record delivery times in different time zones. We corrected it, but it should be fixed in the scanner software.
>
> **Next step.** Try it in two cities for four weeks. Call half of the listed customers, chosen at random, and compare complaints. Stop if calls take the team more than two hours a day.

**Why it works.** The first two sentences are enough to decide. Every claim has a comparison. It names a failure and gives a workaround, and it says how to find out whether the *calls* help, which the data cannot tell.

## The model card

> **Purpose.** Rank tomorrow's parcels by risk of late delivery, to choose which customers to call.
> **Do not use it for** rating drivers, setting prices or refusing parcels. It was not tested for these, and it uses driver history.
>
> **Data.** 61,000 parcels, January to October. Validation: September and October. Test: November and December, used once. Known gap: no parcels from Enugu before October.
>
> **Features.** Distance, promised hours, rain forecast, driver's tenure and past late rate (out of fold, smoothed), acceptance hour, depot. **Left out:** `complaint_calls`, because it is only known after delivery.
>
> **Scores on the test months.** Average precision 0.48 (0.44 to 0.52), rule 0.37. By depot: Lagos 0.52, Kano 0.47, Enugu 0.21.
>
> **Limits.** Trained on one rainy season. A driver's first ten parcels are scored close to the average.
>
> **Retraining.** Monthly, with `python train.py`. The data checks must pass first. If average precision falls below 0.42 on the newest month, stop and investigate.

## What if you wrote these first?

Try it. Create both files with the headings on day one and fill in what you know. The empty lines are your remaining work, and they usually point to something more useful than another model.
