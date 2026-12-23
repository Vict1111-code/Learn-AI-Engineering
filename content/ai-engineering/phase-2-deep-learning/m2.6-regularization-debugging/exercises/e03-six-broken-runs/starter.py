import torch
import torch.nn.functional as F
from torch import nn


def make_data(n=600, seed=0):
    """Four classes of points in 8 dimensions. Not part of any bug."""
    g = torch.Generator().manual_seed(seed)
    centres = 1.5 * torch.randn(4, 8, generator=torch.Generator().manual_seed(99))
    y = torch.randint(0, 4, (n,), generator=g)
    return centres[y] + torch.randn(n, 8, generator=g), y


def make_model(seed=0):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(8, 32), nn.ReLU(), nn.Linear(32, 4))


def accuracy(model, X, y):
    with torch.no_grad():
        return (model(X).argmax(dim=1) == y).float().mean().item()


def run1(steps=150):
    X, y = make_data()
    model = make_model()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    model[2] = nn.Linear(32, 4)                       # a new last layer for our four classes
    nn.init.zeros_(model[2].weight)
    model[0].requires_grad_(False)                    # keep the first layer as it is
    losses = []
    for _ in range(steps):
        loss = F.cross_entropy(model(X), y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        losses.append(loss.item())
    return {"losses": losses, "accuracy": accuracy(model, X, y)}


def run2(steps=150):
    X, y = make_data()
    X = torch.cat([X, torch.full((len(X), 1), 7.0)], dim=1)       # the sensor version, 7 for every row
    X = (X - X.mean(dim=0)) / X.std(dim=0)
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(9, 32), nn.ReLU(), nn.Linear(32, 4))
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    losses = []
    for _ in range(steps):
        loss = F.cross_entropy(model(X), y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        losses.append(loss.item())
    return {"losses": losses, "accuracy": accuracy(model, X, y)}


def run3(batch=300, steps=150):
    X, y = make_data()
    model = make_model()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
    losses = []
    for _ in range(steps):
        i = torch.randperm(len(X))[:batch]
        loss = F.cross_entropy(model(X[i]), y[i], reduction="sum") / 8
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        losses.append(loss.item())
    return {"losses": losses, "accuracy": accuracy(model, X, y)}


def run4(steps=300):
    X, y = make_data()
    model = make_model()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    losses = []
    for _ in range(steps):
        scores = model(X).softmax(dim=1)
        loss = F.cross_entropy(scores, y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        losses.append(loss.item())
    return {"losses": losses, "accuracy": accuracy(model, X, y)}


def run5(steps=400):
    """Class 1 is rare, so its rows are repeated. X is pure noise here: an honest score must be close to 0.5."""
    g = torch.Generator().manual_seed(0)
    X, y = torch.randn(300, 20, generator=g), (torch.arange(300) < 60).long()
    rare = torch.where(y == 1)[0]
    rows = torch.cat([torch.arange(300), rare, rare, rare])           # balance the classes
    rows = rows[torch.randperm(len(rows), generator=g)]
    train, val = rows[:len(rows) * 3 // 4], rows[len(rows) * 3 // 4:]
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(20, 64), nn.ReLU(), nn.Linear(64, 2))
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    for _ in range(steps):
        loss = F.cross_entropy(model(X[train]), y[train])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    recall = [accuracy(model, X[val][y[val] == c], y[val][y[val] == c]) for c in (0, 1)]
    return {"train_rows": train.tolist(), "val_rows": val.tolist(), "balanced_accuracy": sum(recall) / 2}


def run6(steps=200):
    X, y = make_data(seed=0)
    X_server, y_server = make_data(seed=1)
    X, X_server = 20 * X + 100, 20 * X_server + 100   # raw sensor units
    X_server, y_server = X_server[y_server == 2], y_server[y_server == 2]      # today only one kind arrives
    model = make_model()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    mean, std = X.mean(dim=0), X.std(dim=0)
    Z = (X - mean) / std
    for _ in range(steps):
        loss = F.cross_entropy(model(Z), y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    Z_server = (X_server - X_server.mean(dim=0)) / X_server.std(dim=0)
    return {"train_accuracy": accuracy(model, Z, y), "server_accuracy": accuracy(model, Z_server, y_server)}
