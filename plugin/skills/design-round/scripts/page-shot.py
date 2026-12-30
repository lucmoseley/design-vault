import contextlib
import fractions
import io
import math
import struct
import zlib

# measured: tiles this size held Chromium's GPU process near 0.3 GB on a 42,000 px page (#836)
TILE_PIXELS = 1 << 23
# guess: a device scale given to two decimals, as the checks' own are (#836)
SCALE_DENOMINATOR = 100
SHOTS = 2  # guess, #136 ruling:R757-1
UNCAPTURED = "Unable to capture screenshot"

# Playwright's own measure of the page for full_page:
# https://github.com/microsoft/playwright/blob/v1.66.1/packages/playwright-core/src/server/screenshotter.ts
SIZE_JS = """() => {
  const b = document.body, d = document.documentElement;
  if (!d) return null;
  return {
    width: Math.max(b?.scrollWidth ?? 0, d.scrollWidth, b?.offsetWidth ?? 0, d.offsetWidth ?? 0, b?.clientWidth ?? 0, d.clientWidth),
    height: Math.max(b?.scrollHeight ?? 0, d.scrollHeight, b?.offsetHeight ?? 0, d.offsetHeight ?? 0, b?.clientHeight ?? 0, d.clientHeight),
    scale: devicePixelRatio,
  };
}"""


def _bands(top, bottom, width, scale, *, tile_pixels):
    whole = fractions.Fraction(scale).limit_denominator(SCALE_DENOMINATOR).denominator
    step = max(whole, int(tile_pixels / (width * scale * scale)) // whole * whole)
    tops = [top + k * step for k in range(math.ceil((bottom - top) / step))]
    return [(y, min(step, bottom - y)) for y in tops]


def shot(page, **options):
    from playwright.sync_api import Error

    for _ in range(SHOTS - 1):
        try:
            return page.screenshot(**options)
        except Error as exc:
            if UNCAPTURED not in str(exc):
                raise
    return page.screenshot(**options)


def tiles(page, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    size = page.evaluate(SIZE_JS)
    x0, y0, x1, y1 = 0, 0, *((size["width"], size["height"]) if size else (0, 0))
    if size and clip is not None:
        x0 = max(0, min(clip["x"], size["width"]))
        y0 = max(0, min(clip["y"], size["height"]))
        x1 = max(0, min(clip["x"] + clip["width"], size["width"]))
        y1 = max(0, min(clip["y"] + clip["height"], size["height"]))
    if x1 <= x0 or y1 <= y0:
        yield shot(page, full_page=True, clip=clip, **options)
        return
    for y, h in _bands(y0, y1, x1 - x0, size["scale"], tile_pixels=tile_pixels):
        band = {"x": x0, "y": y, "width": x1 - x0, "height": h}
        yield shot(page, full_page=True, clip=band, **options)


def _opened(pngs):
    from PIL import Image

    for png in pngs:
        yield Image.open(io.BytesIO(png))


def _rows(tiles):
    import numpy as np

    for tile in tiles:
        with contextlib.closing(tile):
            yield np.asarray(tile.convert("RGB"))


def tile_rgb(png):
    return next(_rows(_opened([png])))


def rgb(page, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    import numpy as np

    opened = list(_opened(tiles(page, clip, tile_pixels=tile_pixels, **options)))
    out = np.empty((sum(t.height for t in opened), opened[0].width, 3), np.uint8)
    y = 0
    for rows in _rows(opened):
        out[y : y + len(rows)] = rows
        y += len(rows)
    return out


def _chunk(fh, kind, data):
    fh.write(struct.pack(">I", len(data)) + kind + data)
    fh.write(struct.pack(">I", zlib.crc32(kind + data)))


def _header(width, height):
    return struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)


def _write_png(fh, tiles):
    import numpy as np

    start = fh.tell()
    fh.write(b"\x89PNG\r\n\x1a\n")
    _chunk(fh, b"IHDR", _header(0, 0))
    squeeze = zlib.compressobj()
    above, height = None, 0
    for rows in _rows(tiles):
        if above is None:
            above = np.zeros_like(rows[:1])
        up = rows - np.concatenate([above, rows[:-1]])
        above, height = rows[-1:], height + len(rows)
        lines = np.concatenate(
            [np.full((len(rows), 1), 2, np.uint8), up.reshape(len(rows), -1)], axis=1
        )
        _chunk(fh, b"IDAT", squeeze.compress(lines.tobytes()))
    _chunk(fh, b"IDAT", squeeze.flush())
    _chunk(fh, b"IEND", b"")
    end = fh.tell()
    fh.seek(start + 8)
    _chunk(fh, b"IHDR", _header(above.shape[1], height))
    fh.seek(end)


def png(page, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    out = io.BytesIO()
    _write_png(out, _opened(tiles(page, clip, tile_pixels=tile_pixels, **options)))
    return out.getvalue()


def save(page, path, clip=None, *, tile_pixels=TILE_PIXELS, **options):
    with open(path, "wb") as fh:
        _write_png(fh, _opened(tiles(page, clip, tile_pixels=tile_pixels, **options)))
