# Pure Python Image Processor

A small image processor written in core Python only (no NumPy, OpenCV or Pillow).
A grayscale image is a list of rows, each row a list of ints from 0 to 255: `image[row][col]`.
Every function returns a **new** image and never changes the original (checked by an assert at the end of the demo).

## Run it

```bash
python3 image_processor.py
```

Full output is saved in `output.txt`. The test image is 5x5: a gradient on the left and a bright bar on the right.

## Functions

### Pixel-wise (each pixel changed on its own)
| Function | What it does | What the output shows |
|---|---|---|
| `invert` | `255 - p` | 0 becomes 255; the bright bar turns dark |
| `adjust_brightness(img, n)` | adds `n`, clamped to 0-255 | +60 caps the bar at 255; -60 floors the dark side at 0 |
| `threshold(img, cutoff)` | `>= cutoff` gives 255, else 0 | A clean black/white split between gradient and bar |

### Geometric (pixels move)
| Function | What it does | What the output shows |
|---|---|---|
| `flip_horizontal` | reverses each row | The bar moves to the left |
| `flip_vertical` | reverses row order | Top and bottom swap |
| `rotate_90_clockwise` | new row r = old column r read bottom-up | The bar ends up along the bottom |
| `crop(img, top, left, h, w)` | cuts out a window | A 3x3 piece from the middle |

### Neighborhood (uses surrounding pixels)
| Function | What it does | What the output shows |
|---|---|---|
| `convolve` | slides a 3x3 kernel over the image | Shared engine for the two below |
| `box_blur` | average of the pixel and its 8 neighbours | The hard edge between gradient and bar is softened |
| `edge_detect_sobel` | measures brightness change in x and y | High values (255) in the columns where gradient meets bar; near 0 in flat areas |

**Border choice: edge replication.** When the 3x3 kernel hangs off the image, a missing neighbour is replaced by the nearest edge pixel (`get_pixel_clamped`). I chose this because zero padding would add a fake dark frame and create false edges at the border, and cropping the border would make the output smaller than the input. Replication keeps the size and avoids fake edges, which matters for lane/obstacle detection later.

### Bonus: color and PPM
| Function | What it does |
|---|---|
| `parse_ppm` | reads an ASCII PPM (P3) string into an RGB image (pixels are `(r, g, b)` tuples) |
| `invert_rgb` | inverts each channel |
| `rgb_to_grayscale` | `0.299 R + 0.587 G + 0.114 B` (green counts most, as the eye sees it) |

## Environment
Ubuntu 22.04, Python 3.10+, VS Code.

