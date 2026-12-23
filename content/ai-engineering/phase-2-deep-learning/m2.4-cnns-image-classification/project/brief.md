# Project: The Returns Desk

## The real problem
An online shop receives thousands of returned clothes a day. A camera takes a picture, and a machine puts each item on one of ten shelves. A wrong shelf costs a person two minutes. The warehouse manager does not ask for "accuracy". She asks: *how much of the work can the machine take over, which items will it get wrong, and why?*

## What you build
A **public** repository, or a folder `m2.4-returns-desk/` in your solutions repo, built with **your training template from Module 2.3**.

### Data
Download `data.py` below. It loads Fashion-MNIST: 70,000 real product photos in 10 classes, 28 by 28 grey pixels, with fixed parts of 55,000 / 5,000 / 10,000 images. The first call downloads about 30 MB. Do not commit the data.

### Part A: the classifier
1. Two baselines: a linear model and the MLP from your template.
2. Your `SmallResNet` from E02, with at least one sensible augmentation. Compare with and without it on the validation part.
3. Choose everything on the validation part. Use the test part once.

| | Weights | Test accuracy in my run | Time on 2 CPU cores |
|---|---|---|---|
| Linear, 5 epochs | 7,850 | 0.839 | 3 s |
| MLP with 256 neurons, 5 epochs | 203,530 | 0.882 | 6 s |
| Small residual network, 4 epochs, flips | 77,754 | 0.911 | 200 s |

These are single runs. Your CNN should reach a test accuracy of **at least 0.90**.

### Part B: the failure report
1. Confusion matrix as a table and as a picture, with recall and precision per class, using your E03 code.
2. **Failure gallery:** a picture with the 40 most confident mistakes, each with the true class, the predicted class and the confidence. Sort them into at least four groups by reason, and count them. Are some of the labels wrong?
3. The most confused pair: what would a person say? Look at 20 examples of each and write down your own error rate for them.
4. **The manager's question:** draw the share of items the machine decides against its accuracy on them. Which threshold do you recommend if at most 2% of the decided items may be wrong? Choose it on the validation part and check it on the test part.
5. **Robustness:** the score after shifting all test images by 1, 2 and 4 pixels, after making them darker, and after turning them by 15 degrees. Repair the worst one with augmentation and measure again.

### Part C: only 20 photos per class
Five new kinds of clothes arrive, with 20 photos each. `small_task()` in `data.py` gives you the large set of the other five classes, the 100 new photos, and a separate test set.
1. Compare: from zero, frozen features plus a new head, and fine-tuning, with at least 5 seeds each.
2. Add a simple baseline: logistic regression on the raw pixels.
3. Explain the result.

My own means over 5 seeds were 0.684 from zero, 0.657 frozen, 0.712 fine-tuned, and **0.741 for logistic regression on raw pixels**. So the simple model won, and transfer gained little from five narrow classes. Can you do better, for example with augmentation?

4. *Optional, and interesting:* use a ResNet-18 from torchvision that was pretrained on ImageNet as a feature extractor. You must repeat the grey channel three times, enlarge the images, and use the preprocessing that belongs to the weights. I have not measured this one. Report what you find.

### The report
`report.md`, one page, for the manager: what the machine can take over, which items go to a person, the three most important reasons for errors with one picture each, and what you would photograph next to improve it.

### Tests
At least 10 meaningful pytest tests, including: the confusion matrix on a small case you worked out by hand; the parameter count; the network accepts another image size; augmentation never touches validation or test images; a frozen backbone does not change during training, batch norm included; and the threshold is chosen without the test part.

## Out of scope
Object detection, a web app, and a search over many architectures.

## Hints
- Develop on 5,000 images. Use all 55,000 for the final run only.
- A free GPU notebook makes this faster, but a laptop is enough.
- Look at 25 images of each class before you train anything.
- If the CNN is slower than you expect, check that the images are not converted again in every epoch.
