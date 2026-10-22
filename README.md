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
ORIGINAL 5x5
    0  20  40 200 255
   10  30  50 210 250
   20  40  60 220 245
   30  50  70 230 240
   40  60  80 240 235

=== PIXEL-WISE OPERATIONS ===

invert
  255 235 215  55   0
  245 225 205  45   5
  235 215 195  35  10
  225 205 185  25  15
  215 195 175  15  20

adjust_brightness(+60)  (note values capped at 255)
   60  80 100 255 255
   70  90 110 255 255
   80 100 120 255 255
   90 110 130 255 255
  100 120 140 255 255

adjust_brightness(-60)  (note values floored at 0)
    0   0   0 140 195
    0   0   0 150 190
    0   0   0 160 185
    0   0  10 170 180
    0   0  20 180 175

threshold(cutoff=128)
    0   0   0 255 255
    0   0   0 255 255
    0   0   0 255 255
    0   0   0 255 255
    0   0   0 255 255

=== GEOMETRIC OPERATIONS ===

flip_horizontal
  255 200  40  20   0
  250 210  50  30  10
  245 220  60  40  20
  240 230  70  50  30
  235 240  80  60  40

flip_vertical
   40  60  80 240 235
   30  50  70 230 240
   20  40  60 220 245
   10  30  50 210 250
    0  20  40 200 255

rotate_90_clockwise
   40  30  20  10   0
   60  50  40  30  20
   80  70  60  50  40
  240 230 220 210 200
  235 240 245 250 255

crop(top=1, left=1, 3 rows x 3 cols)
   30  50 210
   40  60 220
   50  70 230

=== NEIGHBORHOOD OPERATIONS (borders: edge replication) ===

box_blur (3x3 average)
   10  23  90 167 237
   17  30  97 170 237
   27  40 107 175 237
   37  50 117 180 237
   43  57 123 183 237

edge_detect_sobel
   89 165 255 255 205
  113 179 255 255 160
  113 179 255 255 100
  113 179 255 255  41
   89 165 255 255   7

=== BONUS: COLOR / PPM ===

RGB image parsed from PPM text
  (255,  0,  0) (  0,255,  0) (  0,  0,255)
  (255,255,  0) (255,255,255) (  0,  0,  0)

invert_rgb
  (  0,255,255) (255,  0,255) (255,255,  0)
  (  0,  0,255) (  0,  0,  0) (255,255,255)

rgb_to_grayscale
   76 150  29
  226 255   0

Check passed: the original image was never modified.

