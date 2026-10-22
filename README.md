# Pure Python Image Processor

A small image processor written in core Python only (no NumPy, OpenCV or Pillow).
A grayscale image is a list of rows, and each row is a list of ints from 0 to 255: `image[row][col]`.
Every function returns a **new** image and never changes the original (an assert at the end of the demo checks this).

## How to run

```bash
python3 image_processor.py
```

## Test image (5x5)

A gradient on the left and a bright bar on the right. All the "after" results below start from this image.

```
ORIGINAL 5x5
    0  20  40 200 255
   10  30  50 210 250
   20  40  60 220 245
   30  50  70 230 240
   40  60  80 240 235
```

## 1. Pixel-wise operations

Each pixel is changed on its own, without looking at its neighbours.

### `invert(image)`
Replaces every pixel with `255 - p`. Black becomes white and white becomes black.

```
invert
  255 235 215  55   0
  245 225 205  45   5
  235 215 195  35  10
  225 205 185  25  15
  215 195 175  15  20
```
The bright bar on the right is now dark, and the dark left side is now bright.

### `adjust_brightness(image, amount)`
Adds `amount` to every pixel and clamps the result to 0-255.

```
adjust_brightness(+60)
   60  80 100 255 255
   70  90 110 255 255
   80 100 120 255 255
   90 110 130 255 255
  100 120 140 255 255

adjust_brightness(-60)
    0   0   0 140 195
    0   0   0 150 190
    0   0   0 160 185
    0   0  10 170 180
    0   0  20 180 175
```
With +60, values above 255 are capped at 255. With -60, values below 0 are floored at 0.

### `threshold(image, cutoff=128)`
Pixels at or above the cutoff become 255 (white) and the rest become 0 (black).

```
threshold(cutoff=128)
    0   0   0 255 255
    0   0   0 255 255
    0   0   0 255 255
    0   0   0 255 255
    0   0   0 255 255
```
The image splits cleanly into a black part (gradient) and a white part (bar).

## 2. Geometric operations

Pixels keep their values but move to new positions.

### `flip_horizontal(image)`
Mirrors left to right by reversing every row.

```
flip_horizontal
  255 200  40  20   0
  250 210  50  30  10
  245 220  60  40  20
  240 230  70  50  30
  235 240  80  60  40
```
The bar moves to the left side.

### `flip_vertical(image)`
Mirrors top to bottom by reversing the order of the rows.

```
flip_vertical
   40  60  80 240 235
   30  50  70 230 240
   20  40  60 220 245
   10  30  50 210 250
    0  20  40 200 255
```

### `rotate_90_clockwise(image)`
Rotates 90 degrees clockwise. New row `r` is old column `r` read from bottom to top.

```
rotate_90_clockwise
   40  30  20  10   0
   60  50  40  30  20
   80  70  60  50  40
  240 230 220 210 200
  235 240 245 250 255
```
The bar that was on the right is now along the bottom.

### `crop(image, top, left, crop_h, crop_w)`
Cuts out a window of the given size starting at (`top`, `left`). Raises an error if the window goes outside the image.

```
crop(top=1, left=1, 3 rows x 3 cols)
   30  50 210
   40  60 220
   50  70 230
```

## 3. Neighborhood operations

Each output pixel depends on the pixel and its neighbours, using a 3x3 kernel (`convolve`).

### Border handling: edge replication

When the 3x3 kernel hangs off the edge of the image, a missing neighbour is replaced by the nearest edge pixel (`get_pixel_clamped`).

I chose this because:
- Zero padding would add a fake dark frame and create false edges along the border.
- Cropping the border would make the output smaller than the input.
- Edge replication keeps the same size and adds no fake edges, which matters later for edge and lane detection.

### `box_blur(image)`
Each pixel becomes the average of itself and its 8 neighbours.

```
box_blur (3x3 average)
   10  23  90 167 237
   17  30  97 170 237
   27  40 107 175 237
   37  50 117 180 237
   43  57 123 183 237
```
The sharp jump between the gradient and the bar is softened into a smoother change.

### `edge_detect_sobel(image)`
Measures how fast brightness changes in the x and y directions and combines them into one edge strength.

```
edge_detect_sobel
   89 165 255 255 205
  113 179 255 255 160
  113 179 255 255 100
  113 179 255 255  41
   89 165 255 255   7
```
The highest values (255) are in the columns where the gradient meets the bar, which is the real edge. Flat areas give low values.

## 4. Bonus: color (RGB) and PPM

Color pixels are `(r, g, b)` tuples. `parse_ppm` reads an ASCII PPM (P3) text file by hand.

```
RGB image parsed from PPM text
  (255,  0,  0) (  0,255,  0) (  0,  0,255)
  (255,255,  0) (255,255,255) (  0,  0,  0)

invert_rgb
  (  0,255,255) (255,  0,255) (255,255,  0)
  (  0,  0,255) (  0,  0,  0) (255,255,255)

rgb_to_grayscale
   76 150  29
  226 255   0
```
`rgb_to_grayscale` uses `0.299*R + 0.587*G + 0.114*B`, so green counts most, as the eye sees it.

## Environment

Ubuntu 22.04 (VirtualBox), Python 3.10+, VS Code, Git.
