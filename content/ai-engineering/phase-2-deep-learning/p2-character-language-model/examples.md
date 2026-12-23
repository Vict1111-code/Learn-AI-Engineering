# Example: a results section from another project

This shows how a small results section can look. The case is **invented** (a model that predicts the next bus stop), and all its numbers are made up, so that you can see the form without copying the content.

## The results

> **Question.** Does a network predict the next stop of a bus better than simple counting, and if so, because of what?
>
> **Answer.** Yes, but by less than we expected. On unseen weeks the network has a loss of 0.91 (three seeds, 0.90 to 0.92), and counting the last two stops has 0.97. Most of the gain comes from the time of day, and almost nothing from the size of the network.
>
> | Model | Loss on unseen weeks |
> |---|---|
> | Knows nothing (40 stops) | 3.69 |
> | The most frequent stops | 2.80 |
> | Counting, last two stops | 0.97 |
> | Network, mean of 3 seeds | 0.91 |
>
> | One piece removed | I expected | Measured |
> |---|---|---|
> | No time of day | +0.02 | **+0.05** |
> | Half the width | +0.05 | +0.00 |
> | One stop back instead of eight | +0.20 | +0.04 |
>
> **What I learned.** Two of my three predictions were wrong. I believed that a long history matters. In fact, the last two stops and the clock say almost everything.
>
> **What it cannot do.** It has never seen a road closure. On the two days with a closure, it was worse than counting.
>
> **Not tested.** Other cities, weekends, and training for longer than one hour.

**Why it works.** The answer comes first. The simple method is in the same table as the network. The predictions are shown next to the measurements, also the wrong ones. The spread between seeds is there, so the reader can judge whether 0.06 is a real difference. And it says where the model fails.

## What a sample section can look like

> Prompt, temperature and seed were chosen before I looked. These are the first outputs, not the best ones.
>
> - **Temperature 0.5:** the same three routes again and again, all of them possible
> - **Temperature 1.0:** possible routes with sometimes a strange detour
> - **Temperature 1.5:** stops from two different ends of the city, one after the other
>
> The form is right long before the meaning is: the model learned early that a route begins at a terminus, and never learned that a bus does not turn around in the middle of a bridge.

## What if your transformer does not beat counting?

Then report it, and find out why. Was it trained long enough? Can it memorize one batch? Does it use the positions? A report that explains a failure with evidence passes. A report that hides it does not.
