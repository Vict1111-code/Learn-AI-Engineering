"""Two interleaved half circles ("moons"), synthetic. Plain Python, no libraries. Do not edit.

    from make_data import train, test
    points, labels = train()        # 200 points; test() gives 1,000 others
"""
import math
import random


def moons(n, noise, seed):
    r, points, labels = random.Random(seed), [], []
    for i in range(n):
        angle, label = r.random() * math.pi, i % 2
        x, y = (math.cos(angle), math.sin(angle)) if label == 0 else (1 - math.cos(angle), 0.5 - math.sin(angle))
        points.append((x + r.gauss(0, noise), y + r.gauss(0, noise)))
        labels.append(label)
    return points, labels


def train():
    return moons(200, 0.15, seed=1)


def test():
    return moons(1000, 0.15, seed=2)


if __name__ == "__main__":
    for name, (points, labels) in (("train", train()), ("test", test())):
        print(name, len(points), "points, first:", tuple(round(v, 4) for v in points[0]), "label", labels[0])
