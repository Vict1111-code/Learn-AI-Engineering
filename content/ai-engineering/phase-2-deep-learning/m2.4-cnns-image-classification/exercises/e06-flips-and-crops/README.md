# E06. More photos from the same photos
**Scenario.** The returns desk has only 300 labelled photos of each kind of item, and the camera above the counter is never in exactly the same place. You make new training photos from the old ones: a mirror image, and a small random shift made by padding the photo and cutting out a window at a random place. The label stays the same, so the network learns that left or right, and a few pixels up or down, do not matter. It must be repeatable, it must never touch the original photos, and it must not be used on the test set.

**Task.** A batch is a NumPy array `(N, H, W)` of grayscale images.

- `hflip(X)`: every image mirrored left to right.
- `pad_and_crop(X, pad, offsets)`: pad every image with `pad` zeros on all four sides, then cut out an `H` by `W` window starting at row `dy` and column `dx`, where `offsets[i] = (dy, dx)` for image `i`, with `0 <= dy, dx <= 2 * pad`. An offset of `(pad, pad)` gives back the original image. Raise `ValueError` for an offset outside that range, or a wrong number of offsets.
- `random_offsets(n, pad, seed)`: `n` pairs `(dy, dx)` of Python `int`s, each between 0 and `2 * pad`, drawn with `np.random.default_rng(seed).integers(0, 2 * pad + 1, size=(n, 2))`.
- `augment(X, pad, seed, flip=True)`: with `rng = np.random.default_rng(seed)`, first draw `flips = rng.random(N) < 0.5` and then the offsets with `rng.integers(0, 2 * pad + 1, size=(N, 2))`. Mirror the images where `flips` is `True` (only if `flip` is on), then apply `pad_and_crop`. Return `(new_X, flips)`; when `flip` is off, `flips` is all `False`, but draw it anyway so the offsets stay the same.

None of the functions may change `X`.

**Why this is a piece of the project.** The project compares training with and without augmentation. That comparison is only fair if the augmentation is the same from run to run (a seed) and never leaks into the test images.

**What if** your classes were the digits 2 and 5, or arrows that point left and right? A mirror image of a left arrow is a right arrow, so `hflip` would change the true label while keeping the old one. Use only changes that really do not matter for *your* labels: clothes can be mirrored; text and arrows cannot.
