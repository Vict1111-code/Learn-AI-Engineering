# E05. From a phone photo to the network's input
**Scenario.** A cassava-disease app used by farmers in Benue works in two steps. A detector draws a box around the leaf in the phone photo. Then a small CNN, trained on 48 by 48 grayscale images of leaves in the middle of the frame, says which disease it sees. Most failures in the field are not the CNN's fault: the photo reached it in a different form than the training images. You write the preparation step so that every photo reaches the CNN exactly the way its training images did.

**Task.** A photo is a NumPy array `(H, W, 3)` of `uint8` values in red, green, blue order. A box is `(x, y, w, h)`: the left column, the top row, the width and the height, in pixels.

- `to_gray(img)`: `0.299 * R + 0.587 * G + 0.114 * B` for every pixel, as a float array `(H, W)`.
- `square_box(box, shape)`: a square `(x0, y0, side)` around the centre of the box, with `side = max(w, h)`, made smaller if needed so that it is at most `min(H, W)`, where `(H, W) = shape[:2]`. The centre is `(x + w / 2, y + h / 2)` and `x0 = round(cx - side / 2)`, `y0 = round(cy - side / 2)` (Python's `round`). Then **slide** the square, without changing its size, so that it lies fully inside the photo. Return three `int`s. Raise `ValueError` if `w` or `h` is below 1.
- `resize_nearest(gray, size)`: a `(size, size)` array where output pixel `(i, j)` is input pixel `(i * H // size, j * W // size)`.
- `prepare(img, box, size=48)`: grayscale, cut out the square, resize, divide by 255, and return `float32` values between 0 and 1.

No loops over pixels: use indexing.

**Why this is a piece of the project.** The returns desk photographs items with a different camera than the one that made the training set. The first check in the project report is whether your images look like the training images: same size, same range, same orientation. This function is where that promise is kept.

**What if** the leaf touches the edge of the photo? A square centred on the box would stick out of the image. Sliding it back inside keeps the size the CNN expects, at the cost of a leaf that is a little off-centre. Padding with black would be worse: the network never saw black borders during training.

*Adapted from the 01 Edu subject [emotions-detector](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/emotions-detector) (its preprocessing step: crop around the detected object and make a 48 by 48 grayscale image), rewritten for this course.*
