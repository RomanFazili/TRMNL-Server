"""Pixel art for the battery levels. "#" is black, "+" is grey and "o" is white."""

from markupsafe import Markup

AIRPOD = """
...#####.....
..#ooooo##...
.#oo##oooo###
.#oo##oooo#+#
.#oooooooo#+#
.#oooooooo#+#
..#oooooo####
..#ooo###....
..#ooo#......
..#ooo#......
..#ooo#......
..#ooo#......
..#ooo#......
..#+++#......
...###.......
"""

CASE = """
..################..
.#oooooooooooooooo#.
#oooooooooooooooooo#
#oooooooooooooooooo#
#oooooooooooooooooo#
####################
#oooooooooooooooooo#
#oooooooo##oooooooo#
#oooooooooooooooooo#
#oooooooooooooooooo#
#oooooooooooooooooo#
#oooooooooooooooo++#
#+oooooooooooooo+++#
.#++++++++++++++++#.
..################..
"""

LAPTOP = """
...##################...
...#oooooooooooooooo#...
...#ooooooooooo##ooo#...
...#ooooooooooo##ooo#...
...#oooo+ooooooooooo#...
...#ooo+++oooo+ooooo#...
...#oo+++++oo+++oooo#...
...#o+++++++++++++oo#...
...#++++++++++++++++#...
...##################...
...#o#o#o#o##o#o#o#o#...
.#oo#o#o#o#oo#o#o#o#oo#.
#ooooooo########ooooooo#
########################
.######################.
"""

FITBIT = """
.....##########.....
...##oooooooooo##...
..#ooo########ooo#..
.#oo##........##oo#.
#oo#............#oo#
#oo#............#oo#
#ooo##........##ooo#
#ooooo########ooooo#
#oooooooooo####oooo#
.#+oooooooo#++#oo+#.
..##+++++++#++#+##..
....########++##....
...........####.....
"""

IPHONE = """
.#########.
#ooo###ooo#
#ooooooooo#
#o+o+o+o+o#
#ooooooooo#
#o+o+o+o+o#
#ooooooooo#
#o+o+o+o+o#
#ooooooooo#
#o+o+o+o+o#
#ooooooooo#
#ooooooooo#
#ooooooooo#
#ooooooooo#
#+++++++++#
#+#+#+#+#+#
#+++++++++#
.#########.
"""

DRAWINGS = {
    "left": AIRPOD,
    "right": "\n".join(row[::-1] for row in AIRPOD.split()),
    "case": CASE,
    "laptop": LAPTOP,
    "fitbit": FITBIT,
    "iphone": IPHONE,
}
COLOURS = {"#": "#000", "+": "#aaa", "o": "#fff"}


def pixel_art(name: str, scale: int) -> Markup:
    rows = DRAWINGS[name].split()
    width, height = len(rows[0]), len(rows)
    pixels = "".join(
        f'<path fill="{COLOURS[pixel]}" d="M{x} {y}h1v1h-1z"/>'
        for y, row in enumerate(rows)
        for x, pixel in enumerate(row)
        if pixel in COLOURS
    )
    return Markup(
        f'<svg width="{width * scale}" height="{height * scale}" '
        f'viewBox="0 0 {width} {height}" shape-rendering="crispEdges">{pixels}</svg>'
    )
