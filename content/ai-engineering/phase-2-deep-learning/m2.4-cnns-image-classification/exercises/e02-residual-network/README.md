# E02. A small residual network
**Scenario.** A teammate made your network deeper to improve it, from 8 to 20 layers. It became *worse*, even on the training images. More layers should be able to do at least as well, because the extra ones could simply do nothing. The problem is that "do nothing" is hard to learn. A residual connection makes it the easiest thing in the world.

**Task.**

- `ResidualBlock(in_channels, out_channels, stride=1)`, a `nn.Module`:
  - main path: 3x3 convolution with the given stride and padding 1, batch norm, ReLU, 3x3 convolution with stride 1 and padding 1, batch norm. The convolutions have `bias=False`, because batch norm has its own shift
  - shortcut: the input itself if the shape stays the same, otherwise a 1x1 convolution with the stride and `bias=False`, followed by batch norm
  - output: `relu(main + shortcut)`
  - Set the scale (`weight`) of the **last batch norm in the main path to zero** at the start. The block then begins as "do nothing"
- `SmallResNet(in_channels, classes, widths=(16, 32, 64))`:
  - a 3x3 convolution to `widths[0]` with padding 1 and `bias=False`, batch norm, ReLU
  - one block per width. The first has stride 1, the others have stride 2
  - the mean over height and width, then a linear layer called `head`
- `count_parameters(model)`: the number of trainable numbers.

The network must accept images of different sizes without any change.

**What if** you flattened the image before the last layer instead of taking the mean? The linear layer would be tied to one image size and would hold most of the weights of the network.
