# E06. Count the parameters yourself

**Scenario.** A hospital group in Kumasi wants a small network that reads six vital signs and gives one of three alerts. Before anybody books GPU time, the engineer on call is asked: "How many numbers does this model have, and how much memory will training take?" Frameworks print a summary table with these numbers. You write that table yourself, so that you can answer for a model that does not exist yet, and check the framework when it does.

**Task.** Standard library only.

- `dense_params(n_in, n_out, bias=True)`: a fully connected layer has one weight per input and output, and one bias per output.
- `conv2d_params(c_in, c_out, k, bias=True)`: a `k × k` convolution has `c_out` filters of `c_in * k * k` weights each, plus one bias per filter.
- `embedding_params(vocab, dim)`: one row of `dim` numbers per token.
- `summary(sizes)`: `sizes` is the list of layer widths of an MLP, input first, for example `[6, 16, 8, 3]`. Return a list of rows `(name, outputs, params)`, one per dense layer, named `"dense_1"`, `"dense_2"`, …, followed by a last row `("total", None, total)`. Raise `ValueError` for fewer than two sizes or a size below 1.
- `training_bytes(params, optimizer="adam")`: the first three memory boxes of lesson 1, in `float32`: weights and gradients 4 bytes each per parameter, plus 8 for Adam, 4 for `"momentum"`, 0 for `"sgd"`. Raise `ValueError` for any other optimizer.

**Check yourself on paper first.** `[6, 16, 8, 3]` has `6*16 + 16 = 112`, `16*8 + 8 = 136` and `8*3 + 3 = 27` parameters, 275 in total. Trained with Adam, that is `275 * 16 = 4,400` bytes before any activation.

**What if** you forgot the biases? For this small network you would be off by 27 numbers out of 275, about 10 %. For a large layer with 4,096 inputs and outputs the bias is only 0.02 % of the layer. Small models are where sloppy counting shows.

**What if** the input layer is counted as a layer? It has no weights: it is only the data. A summary that gives it parameters is wrong, and so is a memory estimate built on it.

**Why this is a piece of the project.** Part A of your calculator must count parameters **from the layer list, not typed in by hand**. These functions are that part, for linear, convolution and embedding layers.

*Adapted from the 01 Edu subject [Keras, exercises 2 and 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/keras), rewritten for this course.*
