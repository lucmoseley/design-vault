import contextlib
import fractions
import io
import math
import struct
import zlib

# measured: tiles this size held Chromium's GPU process near 0.3 GB on a 42,000 px page (#836)
TILE_PIXELS = 1 << 23
# guess: a scale given to two decimals, as every caller's is (#836)
SCALE_DENOMINATOR = 100

# Playwright 1.61's own measure of the page for full_page:
# https://github.com/microsoft/playwright/blob/v1.61.0/packages/playwright-core/src/server/screenshotter.ts
SIZE_JS = """() => {
  const b = document.body, d = document.documentElement;
  if (!b || !d) return null;
  return {
    width: Math.max(b.scrollWidth, d.scrollWidth, b.offsetWidth, d.offsetWidth, b.clientWidth, d.clientWidth),
    height: Math.max(b.scrollHeight, d.scrollHeight, b.offsetHeight, d.offsetHeight, b.clientHeight, d.clientHeight),
    scale: devicePixelRatio,
  };
}"""


def _bands(top, bottom, width, scale, *, tile_pixels):
    whole = fractions.Fraction(scale).limit_denominator(SCALE_DENOMINATOR).denominator
    step = max(whole, int(tile_pixels / (width * scale * scale)) // whole * whole)
    tops = [top + k * step for k in range(math.ceil((bottom - top) / step))]
    return [(y, min(step, bottom - y)) for y in tops]


def _tiles(page, clip, tile_pixels, options):
    size = page.evaluate(SIZE_JS)
    x0, y0, x1, y1 = 0, 0, *((size["width"], size["height"]) if size else (0, 0))
    if size and clip is not None:
        x0 = max(0, min(clip["x"], size["width"]))
        y0 = max(0, min(clip["y"], size["height"]))
        x1 = max(0, min(clip["x"] + clip["width"], size["width"]))
        y1 = max(0, min(clip["y"] + clip["height"], size["height"]))
    if x1 <= x0 or y1 <= y0:
        return [page.screenshot(full_page=True, clip=clip, **options)]
    return [
        page.screenshot(
            full_page=True,
            clip={"x": x0, "y": y, "width": x1 - x0, "height": h},
            **options,
        )
        for y, h in _bands(y0, y1, x1 - x0, size["scale"], tile_pixels=tile_pixels)
    ]


def _opened(page, clip, tile_pixels, options):
    from PIL import Image

    return [
        Image.open(io.BytesIO(png)) for png in _tiles(page, clip, tile_pixels, options)
    ]


def image(page, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    from PIL import Image

    tiles = _opened(page, clip, tile_pixels, options)
    out = Image.new(tiles[0].mode, (tiles[0].width, sum(t.height for t in tiles)))
    y = 0
    for tile in tiles:
        with contextlib.closing(tile):
            out.paste(tile.convert(out.mode), (0, y))
            y += tile.height
    return out


def rgb(page, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    import numpy as np

    tiles = _opened(page, clip, tile_pixels, options)
    out = np.empty((sum(t.height for t in tiles), tiles[0].width, 3), np.uint8)
    y = 0
    for tile in tiles:
        with contextlib.closing(tile):
            out[y : y + tile.height] = np.asarray(tile.convert("RGB"))
            y += tile.height
    return out


def _chunk(fh, kind, data):
    fh.write(struct.pack(">I", len(data)) + kind + data)
    fh.write(struct.pack(">I", zlib.crc32(kind + data)))


def _write_png(fh, tiles):
    import numpy as np

    width, height = tiles[0].width, sum(t.height for t in tiles)
    fh.write(b"\x89PNG\r\n\x1a\n")
    _chunk(
        fh,
        b"IHDR",
        struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0),
    )
    squeeze = zlib.compressobj(6)
    above = np.zeros((1, width, 3), np.uint8)
    for tile in tiles:
        with contextlib.closing(tile):
            rows = np.asarray(tile.convert("RGB"))
        up = rows - np.concatenate([above, rows[:-1]])
        above = rows[-1:]
        lines = np.concatenate(
            [np.full((len(rows), 1), 2, np.uint8), up.reshape(len(rows), -1)], axis=1
        )
        _chunk(fh, b"IDAT", squeeze.compress(lines.tobytes()))
    _chunk(fh, b"IDAT", squeeze.flush())
    _chunk(fh, b"IEND", b"")


def png(page, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    out = io.BytesIO()
    _write_png(out, _opened(page, clip, tile_pixels, options))
    return out.getvalue()


def save(page, path, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    tiles = _opened(page, clip, tile_pixels, options)
    with open(path, "wb") as fh:
        _write_png(fh, tiles)
