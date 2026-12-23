# E04. Standing on a trained network
**Scenario.** A clinic has 100 labelled photos of five rare plant diseases. Training from zero is hopeless. But a network that was trained on a large set of other photos already knows about edges, textures and shapes. You keep that knowledge and replace only the last step.

**Task.** Every model here has a last linear layer called `head`. Everything else is the **backbone**.

- `replace_head(model, classes)`: put a new `nn.Linear` with the same number of inputs in place of `model.head`. Return the model.
- `freeze_backbone(model)`: no gradients for the backbone, gradients for the head.
- `training_mode(model)`: training mode, **except** that every `nn.BatchNorm2d` whose own weights are all frozen stays in evaluation mode. Otherwise its running averages keep changing, although you "froze" the network.
- `parameter_groups(model, backbone_lr, head_lr)`: a list of two dicts for an optimizer, first the backbone and then the head, each with `"params"` (a list) and `"lr"`. Leave out frozen parameters. A group without parameters is left out completely.
- `extract_features(model, X, batch_size=256)`: what the head would *receive*, for all rows of `X`, without gradients and in evaluation mode. After the call, the model has its original head, and **every layer** has its original mode, including frozen batch norms. Then a new head can be trained in seconds on these features.

**Hint for the last one.** Put `nn.Identity()` in place of the head for a moment, and put the head back in a `finally` block.

**What if** you trained everything with the head's large learning rate? The new head starts random and sends large, meaningless gradients back. In the first few steps they destroy the knowledge that you wanted to keep.
