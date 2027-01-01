---
id: c04
title: "Looking at failures: confusion, confidence and shortcuts"
minutes: 60
---

## In plain words

A teacher whose class scores 91% does not stop there. She looks at which questions the students missed, reads the worst answers one by one, and checks whether they only got the right answers by copying the pattern of the last test. A confusion matrix tells you which classes are mixed up. A failure gallery shows you the pictures behind the mistakes, starting with the ones the model was most sure about. A shortcut test asks whether the model looks at the object or only at something next to it. The one thing to remember: always look at the mistakes, not only at the score.

## Concept

An accuracy of 91% tells you that something is wrong in 9% of the cases, but not what. For images you have a wonderful advantage over tables: you can *look*. This lesson gives you three tools. The **confusion matrix** shows which classes are mixed up. The **failure gallery** shows the images behind the numbers, with the most confident mistakes first. And a test for **shortcuts** asks whether the network looks at the object at all, or at something that happens to be next to it.

## Deep dive

**The confusion matrix.** Rows are the true classes, columns the predicted ones. The diagonal is right. Read it row by row: "of 1,000 real shirts, 747 were recognized and 97 were called T-shirts". Large values usually come in pairs, because two classes look alike.

**Then ask why.** Three reasons, three different repairs:

- The classes really overlap, and people disagree as well. Merge them, or write a better definition (Module 1.7).
- The images do not show the difference, for example because they are too small. Get better images.
- The model has not seen enough of that kind. Collect more *of exactly these cases*.

**The failure gallery.** Sort the wrong predictions by confidence and look at the first 50. You will usually find wrong labels, unusual views, two objects in one photo, and shortcuts. Write one line for each picture, then count the reasons. This half hour is often worth more than a week of tuning.

**Confidence.** Networks tend to be too sure of themselves. Check the calibration as in Module 1.4. Then use the confidence: let the machine decide the clear cases and send the rest to a person. The useful question is not "how accurate is it?" but "how much work does it take over at the accuracy we need?"

**Shortcuts.** A network uses whatever separates the classes in the *training data*. If all photos of sick animals come from the clinic with the green floor, it learns green floors. The test set has the same green floors, so the test score is excellent. You only notice in a new clinic.

**How to look for shortcuts.**

- Test on data from *another source*: another camera, city or month. This is the best test.
- Cover or change parts of the image. If the prediction survives without the object, or changes with the background, you have found one. This is called an **occlusion test**.
- Compare the scores by source, device and date, not only by class.
- Train on the background alone. If that works, the background contains the answer.

**Split by origin.** Several photos of the same object, patient or place belong on the same side of the split. Otherwise you test on near-copies of the training images, the leak you know from Module 1.7.

**Fairness is an image question too.** Check the scores for the groups of people the system will meet. A face or skin model that works well on average can fail badly on darker skin when the training data contained few such photos.

## Technical example

A network must tell odd digits from even ones. In the training data, a small bright pixel in the corner agrees with the right answer in 98% of the images. Think of a stamp that one laboratory puts on its pictures. For comparison, we also train with a mark that means nothing.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from sklearn.datasets import load_digits
from torch import nn

X, y = load_digits(return_X_y=True)
X, odd = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8), torch.tensor(y % 2 == 1)

def mark(images, where):
    images = images.clone()
    images[where, 0, 0, 0] = 1.0
    return images

print("the mark agrees in   test, same marks   test, no mark   test, mark reversed")
for agree in (0.50, 0.98):
    r = torch.Generator().manual_seed(0)
    marked = torch.where(torch.rand(len(y), generator=r) < agree, odd, ~odd)
    torch.manual_seed(0)
    net = nn.Sequential(nn.Flatten(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 2))
    optimizer = torch.optim.Adam(net.parameters(), lr=0.003)
    train = mark(X, marked)[:1300]
    for _ in range(8):
        for i in torch.randperm(1300).split(64):
            optimizer.zero_grad()
            nn.functional.cross_entropy(net(train[i]), odd[:1300][i].long()).backward()
            optimizer.step()
    answers = odd[1300:]
    tests = (mark(X, marked)[1300:], X[1300:], mark(X[1300:], ~answers))
    s = [((net(t).argmax(1) == 1) == answers).float().mean().item() for t in tests]
    print(f"{agree:>19.0%}   {s[0]:>16.2f}   {s[1]:>13.2f}   {s[2]:>19.2f}")
```

Running it prints something close to this:

```
the mark agrees in   test, same marks   test, no mark   test, mark reversed
                50%               0.90            0.91                  0.90
                98%               0.98            0.82                  0.61
```

Look at the first column alone, and the second model is far better: 0.98 against 0.90. That is the number a normal test set would report. Without the mark, it is the worse model. When the mark is reversed, it falls to 0.61. The model with the "better" score had partly learned to read the stamp.

## Real-life scenario

A hospital group trains a model that finds a lung disease on X-rays, with excellent results on held-out images. In a new hospital it is close to useless. What if they had looked at the failure gallery *by hospital*? In the training data, one hospital treated the serious cases and used a portable machine that leaves a small metal letter on every image. The network had learned the letter. Problems of this kind have been reported in published research, too. The team now splits by hospital, covers the corners of the images, and reports the score of the *worst* hospital next to the average.

## Common mistakes

- Reporting only the accuracy.
- Looking at random failures instead of the most confident ones.
- Splitting photos of the same object across training and test.
- Trusting a test set from the same source as the training data.
- Explaining failures without opening the images.

## Check yourself

1. In a confusion matrix, 104 T-shirts were called shirts and 97 shirts were called T-shirts. Name two different repairs.
2. The machine handles 70% of the images at 99% accuracy. What else must you know before you use it?
3. What if a model still recognizes "boat" after you cover the boat?
4. How would you split a dataset of 5,000 photos of 300 cows?
