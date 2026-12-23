import torch
from torch import nn


def replace_head(model, classes):
    model.head = nn.Linear(model.head.in_features, classes)
    return model


def freeze_backbone(model):
    model.requires_grad_(False)
    model.head.requires_grad_(True)


def training_mode(model):
    model.train()
    for m in model.modules():
        if isinstance(m, nn.BatchNorm2d) and not any(p.requires_grad for p in m.parameters()):
            m.eval()


def parameter_groups(model, backbone_lr, head_lr):
    named = [(name.startswith("head."), p) for name, p in model.named_parameters() if p.requires_grad]
    groups = [{"params": [p for is_head, p in named if is_head == wanted], "lr": lr}
              for wanted, lr in ((False, backbone_lr), (True, head_lr))]
    return [g for g in groups if g["params"]]


@torch.no_grad()
def extract_features(model, X, batch_size=256):
    head, modes = model.head, [(m, m.training) for m in model.modules()]
    model.head = nn.Identity()
    model.eval()
    try:
        return torch.cat([model(x) for x in X.split(batch_size)])
    finally:
        model.head = head
        for m, training in modes:             # one by one: frozen batch norms must stay in evaluation mode
            m.training = training
