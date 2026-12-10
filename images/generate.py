# /// script
# requires-python = ">=3.14"
# dependencies = ["pillow>=12"]
# ///
"""Generate pixel-art images for LED matrices at 8x8, 16x16, 20x20 and 32x32.

Writes one folder per size next to this script, with the same file names in each:

- ``<name>.gif``: animation, black background, no transparency, 500 ms per frame.
- ``<name>.png``: first frame as a static icon, transparent background.

Run with: ``uv run images/generate.py``
"""

from pathlib import Path

from PIL import Image, ImageChops

OUT = Path(__file__).parent
FRAME_MS = 500  # same for every animation

BLACK = (0, 0, 0)
GREEN = (0, 90, 10)
GREEN_DARK = (0, 50, 5)
BROWN = (70, 30, 5)
GOLD = (255, 170, 0)
GOLD_DIM = (120, 70, 0)
RED = (220, 0, 0)
BLUE = (0, 60, 255)
SNOW = (170, 180, 200)
COAL = (3, 3, 3)  # near-black so the Stencil blend still treats it as solid
ORANGE = (255, 70, 0)

BAUBLE_COLOURS = [RED, GOLD, BLUE]

Pixel = tuple[int, int]


def save_gif(frames: list[Image.Image], size: int, name: str) -> None:
    """Save the animation as GIF and its first frame as a transparent PNG."""
    folder = OUT / f"{size}x{size}"
    folder.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        folder / name,
        save_all=True,
        append_images=frames[1:],
        duration=FRAME_MS,
        loop=0,
        optimize=False,
        disposal=1,
    )
    save_icon(frames[0], folder / Path(name).with_suffix(".png"))


def save_icon(frame: Image.Image, path: Path) -> None:
    """Save a frame as PNG with pure black made transparent."""
    rgb = frame.convert("RGB")
    r, g, b = rgb.split()
    alpha = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v else 0)
    rgb.putalpha(alpha)
    rgb.save(path, optimize=True)


def paint(size: int, layers: list[tuple[set[Pixel] | list[Pixel], tuple[int, int, int]]]) -> Image.Image:
    im = Image.new("RGB", (size, size), BLACK)
    px = im.load()
    for pixels, colour in layers:
        for x, y in pixels:
            if 0 <= x < size and 0 <= y < size:
                px[x, y] = colour
    return im


# --- Tree -------------------------------------------------------------------

TREE_SPECS = {
    20: {
        "centre": 10,
        "tiers": [(3, 7, 1), (7, 11, 3), (11, 15, 5)],  # first row, last row, half-width at first row
        "trunk": [(x, y) for y in range(16, 19) for x in (9, 10)],
        "star": [(9, 1), (10, 1), (9, 2), (10, 2)],
        "rays_on": [(9, 0), (10, 0), (8, 1), (11, 1)],
        "rays_off": [(8, 0), (11, 0), (8, 2), (11, 2)],
        "baubles": [(9, 5), (7, 8), (12, 9), (10, 11), (6, 13), (13, 13), (9, 14), (4, 15), (15, 15)],
        "ground": 19,
        "texture": True,
    },
    16: {
        "centre": 8,
        "tiers": [(2, 5, 1), (5, 9, 2), (9, 13, 3)],
        "trunk": [(7, 14), (8, 14)],
        "star": [(7, 1), (8, 1)],
        "rays_on": [(7, 0), (8, 0), (6, 1), (9, 1)],
        "rays_off": [],
        "baubles": [(7, 4), (9, 6), (5, 8), (10, 8), (7, 10), (4, 12), (11, 12), (1, 13), (14, 13)],
        "ground": 15,
        "texture": True,
    },
    32: {
        "centre": 16,
        "tiers": [(5, 10, 1), (10, 17, 3), (17, 26, 5)],
        "trunk": [(x, y) for y in range(27, 30) for x in range(14, 18)],
        "star": [(15, 1), (16, 1), (14, 2), (15, 2), (16, 2), (17, 2), (15, 3), (16, 3)],
        "rays_on": [(15, 0), (16, 0), (13, 2), (18, 2)],
        "rays_off": [],
        "baubles": [
            (16, 7), (14, 9), (18, 11), (13, 13), (16, 14), (20, 15), (10, 16),
            (15, 18), (19, 19), (12, 20), (22, 21), (8, 22), (17, 22), (14, 24),
            (20, 24), (5, 25), (10, 25), (25, 25), (3, 26), (28, 26),
        ],
        "ground": 30,
        "ground_rows": 2,
        "texture": True,
    },
    8: {
        "centre": 4,
        "tiers": [(1, 3, 1), (4, 6, 2)],
        "trunk": [(3, 7), (4, 7)],
        "star": [],
        "rays_on": [(3, 0), (4, 0)],
        "rays_off": [],
        "star_dim": [(3, 0), (4, 0)],
        "baubles": [(4, 2), (2, 3), (5, 4), (3, 5), (0, 6), (7, 6)],
        "ground": None,
        "texture": False,
    },
}


def tree(size: int) -> None:
    spec = TREE_SPECS[size]
    c = spec["centre"]
    body: set[Pixel] = set()
    for top, bottom, hw0 in spec["tiers"]:
        for y in range(top, bottom + 1):
            hw = hw0 + (y - top)
            body.update((x, y) for x in range(c - hw, c + hw))
    light = {p for p in body if not spec["texture"] or (p[0] + p[1]) % 3}
    dark = body - light
    ground = (
        {(x, spec["ground"] + r) for x in range(size) for r in range(spec.get("ground_rows", 1))}
        if spec["ground"] is not None
        else set()
    )

    frames = []
    for f in range(6):
        bright = f % 2 == 0
        layers = [
            (light, GREEN),
            (dark, GREEN_DARK),
            (spec["trunk"], BROWN),
            (ground, SNOW),
            (spec["star"], GOLD),
            (spec["rays_on"], GOLD) if bright else (spec["rays_off"], GOLD_DIM),
        ]
        if not bright and "star_dim" in spec:
            layers.append((spec["star_dim"], GOLD_DIM))
        for i, p in enumerate(spec["baubles"]):
            layers.append(([p], BAUBLE_COLOURS[(i + f) % 3]))
        frames.append(paint(size, layers))
    save_gif(frames, size, "tree.gif")


# --- Snowman ----------------------------------------------------------------

def disc(size: int, cx: float, cy: float, r: float) -> set[Pixel]:
    return {
        (x, y)
        for x in range(size)
        for y in range(size)
        if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r
    }


def mirrored(pixels: list[Pixel], size: int) -> list[Pixel]:
    return pixels + [(size - 1 - x, y) for x, y in pixels]


SNOWMAN_SPECS = {
    32: {
        "head": (16, 10, 5.2),
        "body": (16, 23.5, 8.0),
        "hat": [(x, 5) for x in range(10, 22)] + [(x, y) for y in range(5) for x in range(12, 20)],
        "eyes": [(13, 8), (14, 8), (13, 9), (14, 9), (17, 8), (18, 8), (17, 9), (18, 9)],
        "nose": [(15, 11), (16, 11), (17, 11), (18, 11)],
        "scarf": [(x, y) for y in (15, 16) for x in range(11, 21)]
        + [(x, y) for y in range(17, 20) for x in (19, 20)],
        "tail": [[(19, 20), (20, 20)], [(20, 20), (21, 20)]],
        "buttons": [(x, y) for y in (19, 22, 25) for x in (15, 16)],
        "arms": [
            mirrored([(8, 20), (7, 19), (6, 18), (5, 17), (4, 16), (3, 15), (2, 16), (3, 14)], 32),
            mirrored([(8, 21), (7, 21), (6, 22), (5, 22), (4, 23), (3, 23), (2, 22), (2, 24)], 32),
        ],
        "extra": [
            ([(x, 4) for x in range(12, 20)], GREEN),  # hat band
        ],
    },
    20: {
        "head": (10, 6.5, 3.2),
        "body": (10, 14.5, 5.0),
        "hat": [(x, 3) for x in range(7, 13)] + [(x, y) for y in range(3) for x in range(8, 12)],
        "eyes": [(8, 5), (11, 5)],
        "nose": [(10, 7), (11, 7)],
        "scarf": [(x, 9) for x in range(7, 13)] + [(12, 10)],
        "tail": [[(12, 11)], [(13, 11)]],
        "buttons": [(10, 12), (10, 14), (10, 16)],
        "arms": [
            [(4, 11), (3, 10), (2, 9), (15, 11), (16, 10), (17, 9)],
            [(4, 12), (3, 12), (2, 13), (15, 12), (16, 12), (17, 13)],
        ],
    },
    16: {
        "head": (8, 5.5, 3.0),
        "body": (8, 11.5, 4.0),
        "hat": [(x, 2) for x in range(5, 11)] + [(x, y) for y in range(2) for x in range(6, 10)],
        "eyes": [(6, 4), (9, 4)],
        "nose": [(8, 5), (9, 5)],
        "scarf": [(x, 7) for x in range(5, 11)] + [(10, 8)],
        "tail": [[(10, 9)], [(11, 9)]],
        "buttons": [(8, 10), (8, 12)],
        "arms": [
            [(3, 9), (2, 8), (1, 7), (12, 9), (13, 8), (14, 7)],
            [(3, 10), (2, 10), (1, 11), (12, 10), (13, 10), (14, 11)],
        ],
    },
}

# 8x8 is too small for circles or eyes, so it is drawn by hand (nose only, no blink).
# S snow, R red, O orange, K coal, X arm (always), A arm up, a arm down
SNOWMAN_8 = [
    "...RR...",
    "..RRRR..",
    "..SSSS..",
    "A.SSOS.A",
    ".XRRRRX.",
    "aSSSSSSa",
    ".SSSKSS.",
    "..SSSS..",
]


def snowman(size: int) -> None:
    frames = []
    for f in range(4):
        blink = f == 3
        wave = f % 2
        if size == 8:
            colours = {"S": SNOW, "R": RED, "O": ORANGE, "K": COAL}
            groups: dict[tuple[int, int, int], list[Pixel]] = {}
            for y, row in enumerate(SNOWMAN_8):
                for x, ch in enumerate(row):
                    if ch == "E":
                        colour = SNOW if blink else COAL
                    elif ch == "X" or (ch == "A" and wave == 0) or (ch == "a" and wave == 1):
                        colour = BROWN
                    elif ch in colours:
                        colour = colours[ch]
                    else:
                        continue
                    groups.setdefault(colour, []).append((x, y))
            frames.append(paint(size, [(px, col) for col, px in groups.items()]))
            continue

        spec = SNOWMAN_SPECS[size]
        layers = [
            (disc(size, *spec["head"]) | disc(size, *spec["body"]), SNOW),
            (spec["hat"], RED),
            (spec["eyes"], SNOW if blink else COAL),
            (spec["nose"], ORANGE),
            (spec["scarf"], RED),
            (spec["tail"][wave], RED),
            (spec["buttons"], COAL),
            (spec["arms"][wave], BROWN),
            *spec.get("extra", []),
        ]
        frames.append(paint(size, layers))
    save_gif(frames, size, "snowman.gif")


# --- Penguin ----------------------------------------------------------------

NAVY = (20, 30, 90)  # stands in for black, which would be invisible on LEDs


def ellipse(size: int, cx: float, cy: float, rx: float, ry: float) -> set[Pixel]:
    return {
        (x, y)
        for x in range(size)
        for y in range(size)
        if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1
    }


PENGUIN_SPECS = {
    32: {
        "head": (16, 11, 6.0),
        "body": (16, 21.5, 9.0, 9.0),
        "face": (16, 11.5, 4.5, 3.5),
        "belly": (16, 22.5, 6.0, 7.5),
        "eyes": [(13, 10), (14, 10), (13, 11), (14, 11), (17, 10), (18, 10), (17, 11), (18, 11)],
        "lids": [(13, 11), (14, 11), (17, 11), (18, 11)],
        "beak": [(14, 13), (15, 13), (16, 13), (17, 13), (15, 14), (16, 14)],
        "feet": [(x, 31) for x in (11, 12, 13, 14, 17, 18, 19, 20)] + [(x, 30) for x in (12, 13, 18, 19)],
        "hat": [(x, 5) for x in range(11, 21)] + [(x, 4) for x in range(12, 20)]
        + [(x, 3) for x in range(13, 19)] + [(x, 2) for x in range(15, 19)] + [(17, 1), (18, 1), (19, 1)],
        "trim": [(x, 6) for x in range(10, 22)],
        "pompom": [(20, 0), (21, 0), (20, 1), (21, 1)],
        "flipper": (6.2, 21.5, 1.7, 5.0),
        "flipper_up": [(24 + t, y - t) for t in range(5) for y in (17, 18, 19, 20)],
    },
    20: {
        "head": (10, 7, 4.0),
        "body": (10, 13.5, 6.0, 5.5),
        "face": (10, 7.5, 3.0, 2.2),
        "belly": (10, 14, 4.0, 4.5),
        "eyes": [(8, 7), (11, 7)],
        "lids": [],
        "beak": [(9, 9), (10, 9)],
        "feet": [(6, 19), (7, 19), (8, 19), (11, 19), (12, 19), (13, 19)],
        "hat": [(10, 1), (11, 1), (12, 1)] + [(x, 2) for x in range(8, 13)] + [(x, 3) for x in range(7, 13)],
        "trim": [(x, 4) for x in range(6, 14)],
        "pompom": [(13, 0)],
        "flipper": (3.9, 13.5, 1.2, 3.2),
        "flipper_up": [(16, 12), (16, 11), (17, 11), (17, 10), (18, 10), (18, 9)],
    },
    16: {
        "head": (8, 6, 3.4),
        "body": (8, 11, 5.0, 4.2),
        "face": (8, 6.5, 2.5, 1.8),
        "belly": (8, 11.5, 3.2, 3.3),
        "eyes": [(6, 6), (9, 6)],
        "lids": [],
        "beak": [(7, 7), (8, 7)],
        "feet": [(5, 15), (6, 15), (9, 15), (10, 15)],
        "hat": [(8, 1), (9, 1), (10, 1)] + [(x, 2) for x in range(6, 11)],
        "trim": [(x, 3) for x in range(5, 11)],
        "pompom": [(11, 0)],
        "flipper": (2.9, 11.0, 1.0, 2.6),
        "flipper_up": [(13, 10), (13, 9), (14, 9), (14, 8), (15, 8)],
    },
}

# 8x8 drawn by hand: N navy, W white, R red, O orange, a flippers down, A right flipper up
PENGUIN_8 = [
    "....RW..",
    "...RRR..",
    "..NWWN..",
    "..NOON.A",
    ".NNWWNN.",
    ".NWWWWN.",
    "aNWWWWNa",
    ".OO..OO.",
]


def flippers(size: int, spec: dict, wave: int) -> set[Pixel]:
    left = ellipse(size, *spec["flipper"])
    right = {(size - 1 - x, y) for x, y in left}
    return left | (set(spec["flipper_up"]) if wave else right)


def penguin(size: int) -> None:
    frames = []
    for f in range(4):
        blink = f == 3
        wave = 1 if f == 1 else 0
        if size == 8:
            wave = f % 2  # no blink at 8x8, so wave on alternate frames
            colours = {"N": NAVY, "W": SNOW, "R": RED, "O": ORANGE}
            groups: dict[tuple[int, int, int], list[Pixel]] = {}
            for y, row in enumerate(PENGUIN_8):
                for x, ch in enumerate(row):
                    if ch == "A" and wave:
                        colour = NAVY
                    elif ch == "a" and (x == 0 or not wave):
                        colour = NAVY
                    elif ch in colours:
                        colour = colours[ch]
                    else:
                        continue
                    groups.setdefault(colour, []).append((x, y))
            frames.append(paint(size, [(px, col) for col, px in groups.items()]))
            continue

        spec = PENGUIN_SPECS[size]
        layers = [
            (disc(size, *spec["head"]) | ellipse(size, *spec["body"]), NAVY),
            (flippers(size, spec, wave), NAVY),
            (ellipse(size, *spec["face"]), SNOW),
            (ellipse(size, *spec["belly"]), SNOW),
            (spec["eyes"], SNOW if blink else COAL),
            (spec["lids"] if blink else [], COAL),
            (spec["beak"], ORANGE),
            (spec["feet"], ORANGE),
            (spec["hat"], RED),
            (spec["trim"], SNOW),
            (spec["pompom"], SNOW),
        ]
        frames.append(paint(size, layers))
    save_gif(frames, size, "penguin.gif")


# --- Santa (face) -----------------------------------------------------------

SKIN = (255, 150, 110)
NOSE = (230, 70, 60)
CHEEK = (255, 60, 90)
MOUTH = (90, 0, 0)

# Hand-drawn sizes. R hat, W white, S skin, K eye, N nose, C cheek, M mouth (white when closed)
SANTA_ART = {
    8: [
        "...RRRW.",
        "..RRRR..",
        ".WWWWWW.",
        ".SKSSKS.",
        "WCSNNSCW",
        "WWWMMWWW",
        ".WWWWWW.",
        "..WWWW..",
    ],
    16: [
        "......RRRR.WW...",
        ".....RRRRRRWW...",
        "....RRRRRR......",
        "...WWWWWWWWWW...",
        "...WWWWWWWWWW...",
        "...SSSSSSSSSS...",
        "...SSKSSSSKSS...",
        "..WSSSSNNSSSSW..",
        "..WCSSSNNSSSCW..",
        "..WWWWWWWWWWWW..",
        "..WWWWWMMWWWWW..",
        "..WWWWWWWWWWWW..",
        "...WWWWWWWWWW...",
        "....WWWWWWWW....",
        ".....WWWWWW.....",
        ".......WW.......",
    ],
    20: [
        "........RRRR.WW.....",
        ".......RRRRRRWW.....",
        "......RRRRRRR.......",
        ".....RRRRRRRRR......",
        "....WWWWWWWWWWWW....",
        "....WWWWWWWWWWWW....",
        "....SSSSSSSSSSSS....",
        "....SSSKSSSSKSSS....",
        "...WSSSSSNNSSSSSW...",
        "...WSCCSSNNSSCCSW...",
        "...WWWWWWWWWWWWWW...",
        "...WWWWWWMMWWWWWW...",
        "...WWWWWWWWWWWWWW...",
        "....WWWWWWWWWWWW....",
        "....WWWWWWWWWWWW....",
        ".....WWWWWWWWWW.....",
        "......WWWWWWWW......",
        ".......WWWWWW.......",
        "........WWWW........",
        "....................",
    ],
}

SANTA_FRAMES = ["closed", "open", "closed", "open", "closed", "blink"]


def santa_32(state: str) -> Image.Image:
    size = 32
    beard = {(x, y) for x, y in ellipse(size, 16, 19, 12, 12.5) if y >= 14}
    face = ellipse(size, 16, 15, 8.5, 5)
    trim = {(x, y) for x in range(6, 26) for y in range(8, 11)} - {(6, 8), (25, 8), (6, 10), (25, 10)}
    hat = set()
    for y in range(1, 8):
        t = (7 - y) / 6
        hat.update((x, y) for x in range(round(8 + 12 * t), round(24 + 0 * t) + 1))
    moustache = ellipse(size, 12.5, 20, 4.2, 1.7) | ellipse(size, 19.5, 20, 4.2, 1.7)
    eyes = [(11, 13), (12, 13), (11, 14), (12, 14), (19, 13), (20, 13), (19, 14), (20, 14)]
    layers = [
        (beard, SNOW),
        (face, SKIN),
        (moustache, SNOW),
        (trim, SNOW),
        (hat, RED),
        (disc(size, 26, 2, 2.2), SNOW),
        ([(x, 12) for x in (10, 11, 12, 13, 18, 19, 20, 21)], SNOW),  # eyebrows
        (eyes, SKIN if state == "blink" else COAL),
        ([(11, 14), (12, 14), (19, 14), (20, 14)] if state == "blink" else [], COAL),
        ([(15, 16), (16, 16), (14, 17), (15, 17), (16, 17), (17, 17)], NOSE),
        (mirrored([(9, 16), (10, 16), (9, 17), (10, 17)], size), CHEEK),
        (ellipse(size, 16, 22.5, 2.2, 1.4) if state == "open" else set(), MOUTH),
    ]
    return paint(size, layers)


def santa(size: int) -> None:
    frames = []
    for state in SANTA_FRAMES:
        if size == 32:
            frames.append(santa_32(state))
            continue
        art = SANTA_ART[size]
        assert len(art) == size and all(len(r) == size for r in art), size
        colours = {"R": RED, "W": SNOW, "S": SKIN, "N": NOSE, "C": CHEEK}
        groups: dict[tuple[int, int, int], list[Pixel]] = {}
        for y, row in enumerate(art):
            for x, ch in enumerate(row):
                if ch == "K":
                    colour = SKIN if state == "blink" else COAL
                elif ch == "M":
                    colour = MOUTH if state == "open" else SNOW
                elif ch in colours:
                    colour = colours[ch]
                else:
                    continue
                groups.setdefault(colour, []).append((x, y))
        frames.append(paint(size, [(px, col) for col, px in groups.items()]))
    save_gif(frames, size, "santa.gif")


# --- Elf (full body) --------------------------------------------------------

SMILE = (180, 20, 40)
HAT_GREEN = (0, 140, 30)

# G green, Y gold, W white, S skin, K eye, C cheek, M smile, R red suit, B belt,
# X left sleeve, x left hand, a/h right sleeve/hand down, A/H right sleeve/hand up (wave)
ELF_ART = {
    8: [
        "....TY..",
        "...TT...",
        "..WWWW..",
        ".SKSSKSA",
        "..SSSS.A",
        ".XRRRRR.",
        ".XBYYBa.",
        "..G..G..",
    ],
    16: [
        ".........TY.....",
        "........TT......",
        ".......TTT......",
        "......TTTT......",
        ".....TTTTTT.....",
        "....SWWWWWWS....",
        "....SSKSSKSS....",
        ".....SSMMSS...H.",
        "......SSSS...A..",
        "....WWWWWWWWA...",
        "...XRRRRRRRRa...",
        "...XRRRRRRRRa...",
        "...xBBBYYBBBh...",
        "....RRRRRRRR....",
        ".....LL..LL.....",
        "....GGG..GGG....",
    ],
    20: [
        "............TY......",
        "...........TT.......",
        "..........TTT.......",
        ".........TTTT.......",
        "........TTTTT.......",
        ".......TTTTTTT......",
        "......WWWWWWWW......",
        "....S.SSSSSSSS.S....",
        ".....SSKSSSSKSS.....",
        "......SCSSSSCS......",
        "......SSMSSMSS....H.",
        ".......SSMMSS....A..",
        "......WWWWWWWW..A...",
        "....XRRRRRRRRRRa....",
        "....XRRRRRRRRRRa....",
        "....xBBBBYYBBBBh....",
        ".....RRRRRRRRRR.....",
        "......LLL..LLL......",
        "......LLL..LLL......",
        "....GGGGG..GGGGG....",
    ],
}

ELF_FRAMES = ["normal", "wave", "normal", "blink"]


def elf_32(state: str) -> Image.Image:
    size = 32
    hat = set()
    for y in range(2, 10):
        t = (y - 2) / 7
        hat.update((x, y) for x in range(round(17 - 7 * t), round(20 + 1 * t) + 1))
    hat |= {(20, 1), (21, 1), (21, 0)}
    ear = [(8, 13), (7, 13), (6, 12), (5, 11), (8, 14), (7, 14), (8, 15)]
    eyes = [(12, 14), (13, 14), (12, 15), (13, 15), (18, 14), (19, 14), (18, 15), (19, 15)]
    body = {(x, y) for x in range(9, 23) for y in range(23, 28)} - {(9, 27), (22, 27)}
    arm_left = [(x, y) for x in (7, 8) for y in range(22, 27)]
    hand_left = [(7, 27), (8, 27)]
    if state == "wave":
        arm_right = [(23 + t, 22 - t) for t in range(5)] + [(24 + t, 22 - t) for t in range(5)]
        hand_right = [(27, 16), (28, 16), (27, 15), (28, 15)]
    else:
        arm_right = [(31 - x, y) for x, y in arm_left]
        hand_right = [(31 - x, y) for x, y in hand_left]
    layers = [
        (ellipse(size, 16, 15.5, 6.5, 4.8), SKIN),
        (mirrored(ear, size), SKIN),
        (hat, RED),
        (disc(size, 23, 1.5, 1.6), GOLD),
        ({(x, y) for x in range(9, 23) for y in (10, 11)}, HAT_GREEN),
        (eyes, SKIN if state == "blink" else COAL),
        ([(12, 15), (13, 15), (18, 15), (19, 15)] if state == "blink" else [], COAL),
        (mirrored([(10, 17), (11, 17)], size), CHEEK),
        ([(13, 18), (14, 19), (15, 19), (16, 19), (17, 19), (18, 18)], SMILE),
        ({(x, y) for x in range(9, 23) for y in (21, 22)}, HAT_GREEN),
        (body, RED),
        (arm_left + arm_right, RED),
        (hand_left + hand_right, SKIN),
        ({(x, 26) for x in range(9, 23)}, BROWN),
        ([(14, 25), (15, 25), (16, 25), (17, 25), (14, 26), (17, 26), (14, 27), (15, 27), (16, 27), (17, 27)], GOLD),
        ({(x, y) for y in range(28, 31) for x in (11, 12, 13, 18, 19, 20)}, RED),
        ({(x, 31) for x in list(range(8, 14)) + list(range(18, 24))} | {(8, 30), (23, 30)}, HAT_GREEN),
    ]
    return paint(size, layers)


def elf(size: int) -> None:
    frames = []
    for state in ELF_FRAMES:
        if size == 32:
            frames.append(elf_32(state))
            continue
        art = ELF_ART[size]
        assert len(art) == size and all(len(r) == size for r in art), size
        colours = {
            "T": RED, "L": RED, "G": HAT_GREEN, "Y": GOLD, "W": HAT_GREEN, "S": SKIN, "C": CHEEK, "M": SMILE,
            "R": RED, "B": BROWN, "X": RED, "x": SKIN,
        }
        wave = state == "wave"
        groups: dict[tuple[int, int, int], list[Pixel]] = {}
        for y, row in enumerate(art):
            for x, ch in enumerate(row):
                if ch == "K":
                    colour = SKIN if state == "blink" else COAL
                elif ch in "ah":
                    if wave:
                        continue
                    colour = RED if ch == "a" else SKIN
                elif ch in "AH":
                    if not wave:
                        continue
                    colour = RED if ch == "A" else SKIN
                elif ch in colours:
                    colour = colours[ch]
                else:
                    continue
                groups.setdefault(colour, []).append((x, y))
        frames.append(paint(size, [(px, col) for col, px in groups.items()]))
    save_gif(frames, size, "elf.gif")


if __name__ == "__main__":
    for s in (8, 16, 20, 32):
        tree(s)
        snowman(s)
        penguin(s)
        santa(s)
        elf(s)
