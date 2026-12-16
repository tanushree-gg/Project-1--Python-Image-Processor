"""Pure Python image processor (no NumPy / OpenCV / Pillow).

A grayscale image is a list of rows, and each row is a list of ints 0-255:
    image[row][col]
Every function returns a NEW image and never modifies the one passed in.
"""

# ---------------------------------------------------------------- helpers

def clamp(value, low=0, high=255):
    """Keep a value inside [low, high]."""
    return max(low, min(high, value))


def make_image(rows):
    """Build a fresh copy of an image (used to make test images)."""
    return [list(row) for row in rows]


def height(image):
    return len(image)


def width(image):
    return len(image[0])


def show(title, image):
    """Print an image as an aligned grid."""
    print(title)
    for row in image:
        print("  " + " ".join(f"{p:3d}" for p in row))
    print()


# -------------------------------------------------- 1. pixel-wise operations

def invert(image):
    """Photographic negative: 0 becomes 255, 255 becomes 0."""
    return [[255 - p for p in row] for row in image]


def adjust_brightness(image, amount):
    """Add `amount` to every pixel (negative darkens), clamped to 0-255."""
    return [[clamp(p + amount) for p in row] for row in image]


def threshold(image, cutoff=128):
    """Pixels >= cutoff become 255 (white), the rest become 0 (black)."""
    return [[255 if p >= cutoff else 0 for p in row] for row in image]


# ------------------------------------------------------ 2. geometric ops

def flip_horizontal(image):
    """Mirror left-right (reverse every row)."""
    return [row[::-1] for row in image]


def flip_vertical(image):
    """Mirror top-bottom (reverse the order of the rows)."""
    return [list(row) for row in image[::-1]]


def rotate_90_clockwise(image):
    """Rotate 90 degrees clockwise. Output is width x height.

    New row r is old column r, read from bottom to top.
    """
    h, w = height(image), width(image)
    return [[image[h - 1 - r][c] for r in range(h)] for c in range(w)]


def crop(image, top, left, crop_h, crop_w):
    """Cut out a crop_h x crop_w window whose top-left corner is (top, left)."""
    if top < 0 or left < 0 or top + crop_h > height(image) or left + crop_w > width(image):
        raise ValueError("crop window falls outside the image")
    return [row[left:left + crop_w] for row in image[top:top + crop_h]]


# ------------------------------------------------- 3. neighborhood ops

def get_pixel_clamped(image, r, c):
    """Read a pixel; coordinates outside the image snap to the nearest edge.

    This is the BORDER STRATEGY ("edge replication"): when a 3x3 kernel hangs
    off the image, the missing neighbours are copies of the closest edge
    pixel. Why this choice:
      * zero padding would invent a dark frame and bias edges toward black,
      * cropping the border would make the output smaller than the input,
      * replication keeps the same size and doesn't add fake edges, which
        matters for later edge / lane detection.
    """
    r = clamp(r, 0, height(image) - 1)
    c = clamp(c, 0, width(image) - 1)
    return image[r][c]


def convolve(image, kernel, divisor=1, offset=0):
    """Slide a small odd-sized kernel over the image (correlation form).

    result = clamp(sum(neighbour * weight) / divisor + offset)
    """
    k = len(kernel) // 2  # kernel radius: 1 for a 3x3
    out = []
    for r in range(height(image)):
        new_row = []
        for c in range(width(image)):
            total = 0
            for kr in range(-k, k + 1):
                for kc in range(-k, k + 1):
                    total += get_pixel_clamped(image, r + kr, c + kc) * kernel[kr + k][kc + k]
            new_row.append(clamp(round(total / divisor + offset)))
        out.append(new_row)
    return out


def box_blur(image):
    """3x3 average blur: each pixel becomes the mean of itself and its 8 neighbours."""
    kernel = [[1, 1, 1],
              [1, 1, 1],
              [1, 1, 1]]
    return convolve(image, kernel, divisor=9)


# ---------------------------------------------------- 4. bonus: color

def rgb_to_grayscale(rgb_image):
    """Convert an RGB image (pixels are (r, g, b) tuples) to grayscale.

    Uses the standard luminance weights: green looks brightest to the eye.
    """
    return [[round(0.299 * r + 0.587 * g + 0.114 * b) for (r, g, b) in row]
            for row in rgb_image]


def invert_rgb(rgb_image):
    """Invert each colour channel of an RGB image."""
    return [[(255 - r, 255 - g, 255 - b) for (r, g, b) in row] for row in rgb_image]


def show_rgb(title, image):
    """Print an RGB image as an aligned grid of (r, g, b) tuples."""
    print(title)
    for row in image:
        print("  " + " ".join(f"({r:3d},{g:3d},{b:3d})" for (r, g, b) in row))
    print()


# ------------------------------------------------------------------ demo

def make_test_image():
    """A 5x5 test image: gradient on the left, bright vertical bar on the right."""
    return make_image([
        [  0,  20, 40, 200, 255],
        [ 10,  30, 50, 210, 250],
        [ 20,  40, 60, 220, 245],
        [ 30,  50, 70, 230, 240],
        [ 40,  60, 80, 240, 235],
    ])


def make_rgb_test_image():
    """A 3x2 RGB test image: each pixel is an (r, g, b) tuple."""
    return [
        [(255, 0, 0), (0, 255, 0), (0, 0, 255)],
        [(255, 255, 0), (255, 255, 255), (0, 0, 0)],
    ]


def ask_int(prompt, default):
    """Ask for a whole number; press Enter to accept the default."""
    text = input(f"{prompt} [{default}]: ").strip()
    if text == "":
        return default
    try:
        return int(text)
    except ValueError:
        print(f"  '{text}' is not a whole number, using {default}.")
        return default


def run_all(original):
    """Run every operation in order (the full demo)."""
    print("=== PIXEL-WISE OPERATIONS ===\n")
    show("invert", invert(original))
    show("adjust_brightness(+60)  (note values capped at 255)", adjust_brightness(original, 60))
    show("adjust_brightness(-60)  (note values floored at 0)", adjust_brightness(original, -60))
    show("threshold(cutoff=128)", threshold(original, 128))

    print("=== GEOMETRIC OPERATIONS ===\n")
    show("flip_horizontal", flip_horizontal(original))
    show("flip_vertical", flip_vertical(original))
    show("rotate_90_clockwise", rotate_90_clockwise(original))
    show("crop(top=1, left=1, 3 rows x 3 cols)", crop(original, 1, 1, 3, 3))

    print("=== NEIGHBORHOOD OPERATIONS (borders: edge replication) ===\n")
    show("box_blur (3x3 average)", box_blur(original))

    print("=== BONUS: COLOR (RGB) ===\n")
    run_rgb()


def run_rgb():
    """Show the color (RGB) operations."""
    rgb = make_rgb_test_image()
    show_rgb("RGB test image", rgb)
    show_rgb("invert_rgb", invert_rgb(rgb))
    show("rgb_to_grayscale", rgb_to_grayscale(rgb))


MENU = """
================ IMAGE PROCESSOR ================
 Pixel-wise            Geometric
  1) invert             4) flip horizontal
  2) brightness         5) flip vertical
  3) threshold          6) rotate 90 clockwise
                        7) crop
 Neighborhood          Bonus
  8) box blur           9) color (RGB) demo

 10) run everything     0) quit
=================================================
"""


def main():
    original = make_test_image()
    snapshot = make_image(original)  # to prove the original is never changed

    while True:
        print(MENU)
        show("ORIGINAL 5x5", original)
        try:
            choice = input("Choose an option: ").strip()
        except EOFError:
            break
        print()

        # match/case needs Python 3.10+
        match choice:
            case "1":
                show("invert", invert(original))
            case "2":
                amount = ask_int("Brightness amount (negative darkens)", 60)
                show(f"adjust_brightness({amount:+d})", adjust_brightness(original, amount))
            case "3":
                cutoff = ask_int("Threshold cutoff (0-255)", 128)
                show(f"threshold(cutoff={cutoff})", threshold(original, cutoff))
            case "4":
                show("flip_horizontal", flip_horizontal(original))
            case "5":
                show("flip_vertical", flip_vertical(original))
            case "6":
                show("rotate_90_clockwise", rotate_90_clockwise(original))
            case "7":
                top = ask_int("Top row", 1)
                left = ask_int("Left column", 1)
                crop_h = ask_int("Crop height (rows)", 3)
                crop_w = ask_int("Crop width (columns)", 3)
                try:
                    show(f"crop(top={top}, left={left}, {crop_h}x{crop_w})",
                         crop(original, top, left, crop_h, crop_w))
                except ValueError as error:
                    print(f"  Error: {error}\n")
            case "8":
                show("box_blur (3x3 average, edge replication at borders)", box_blur(original))
            case "9":
                run_rgb()
            case "10":
                run_all(original)
            case "0":
                break
            case _:
                print("  Invalid choice, enter a number from 0 to 10.\n")

    # Check: no function changed the original.
    assert original == snapshot, "an operation modified the original image!"
    print("Check passed: the original image was never modified.")


if __name__ == "__main__":
    main()