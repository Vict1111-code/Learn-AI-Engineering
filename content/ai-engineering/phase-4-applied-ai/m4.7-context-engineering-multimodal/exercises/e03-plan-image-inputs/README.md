# E03. Plan image inputs: tokens, downscaling, crops and a budget

**Scenario.** Your claims assistant receives several photos per claim: the receipt, the damaged item, the delivery label. Some are 12-megapixel phone photos, and the small print on the receipt does not survive downscaling. You write the planner that runs before each call: it predicts what size the model will see and what each image costs, crops where a region is given, and keeps the most important images within an image budget.

Only the Python standard library is needed. Use the patch formula from lesson 4.

**Task.** In `solution.py`:

- `TIERS = {"standard": (1568, 1568), "high": (2576, 4784)}`: the maximum long edge in pixels and maximum tokens per image.
- `image_tokens(w, h)`: `ceil(w / 28) * ceil(h / 28)`.
- `fit(w, h, tier)`: raise `ValueError` if `w` or `h` is below 1 or above 8000. Otherwise let `s = min(1.0, max_edge / max(w, h))` and the size be `(round(w * s), round(h * s))`; while that size costs more than the tier's maximum tokens, multiply `s` by 0.99 and recompute. Return `(width, height, tokens)`.
- `crop(w, h, box)`: `box` is `(left, top, right, bottom)` in pixels. Clamp it to the image (0 to `w`, 0 to `h`) and return `(right - left, bottom - top)`. Raise `ValueError` if the clamped box is empty.
- `plan(images, tier, budget)`: each image is a dict with `name`, `w`, `h`, `priority` (smaller is more important) and an optional `crop` box. Consider images in priority order (ties keep list order). Each one's size is its crop (if given) or the full image, passed through `fit`. Add it if its tokens fit what is left of `budget`, otherwise skip it and go on. Return `{"sent": [...], "skipped": [...], "tokens": total}` where `sent` lists `{"name", "w", "h", "tokens"}` and `skipped` lists names, **both in the original list order**.
- `cost(tokens, dollars_per_million)`: the price of that many input tokens, rounded to 6 decimal places.

**What if** you sent the full receipt photo instead of cropping the total? On the standard tier a 4032 x 3024 photo becomes 1270 x 952, about a tenth of its pixels, so 30-pixel digits become about 9 pixels tall. A crop of the bottom of the receipt keeps them at full size, often for fewer tokens.
