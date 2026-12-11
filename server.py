import functools
import http.server
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def make_icon_png(path: str, size: int) -> None:
    w, h = size, size
    scale = size / 128.0
    rows = []
    for y in range(h):
        row = bytearray([0])
        sy = y / scale
        for x in range(w):
            sx = x / scale
            r, g, b, a = 32, 18, 12, 255
            dx = (sx - 64) / 44.0
            dy = (sy - 66) / 22.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                r, g, b = 217, 119, 6
                if d2 <= 0.72:
                    r, g, b = 245, 158, 11
                for k in (-22, -7, 8, 23):
                    if abs((sx - 64 - k) - (sy - 66) * 0.65) < 2.8 and abs(sy - 66) < 14:
                        r, g, b = 254, 240, 138
            if (sx - 44) ** 2 + (sy - 32) ** 2 <= 6 ** 2 or (sx - 64) ** 2 + (sy - 26) ** 2 <= 7 ** 2 or (sx - 84) ** 2 + (sy - 32) ** 2 <= 6 ** 2:
                r, g, b = 254, 243, 199
            row.extend((r, g, b, a))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def ensure_icons() -> None:
    make_icon_png(os.path.join(ROOT, "icon.png"), 128)
    make_icon_png(os.path.join(ROOT, "icon-192.png"), 192)
    make_icon_png(os.path.join(ROOT, "icon-512.png"), 512)


def main() -> None:
    ensure_icons()
    handler = functools.partial(NoCacheHandler, directory=ROOT)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8795), handler)
    print("Baton Bakery 3D server listening on http://0.0.0.0:8795/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
