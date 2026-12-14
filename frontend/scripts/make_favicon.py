#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成站点图标（纯标准库，无第三方依赖）

产出 frontend/public/ 下：
    favicon.svg       浏览器标签页图标（时钟 = 7×24）
    favicon.ico       32+16 内嵌 PNG，给旧浏览器/书签兜底
    favicon-192.png   apple-touch-icon

配色取 main.tsx 的 colorPrimary (#1668dc)。
用法： python3 frontend/scripts/make_favicon.py
"""
from __future__ import annotations
import math
import os
import struct
import zlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "public")
BG = (0x16, 0x68, 0xdc)
FG = (0xff, 0xff, 0xff)

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" role="img" aria-label="CSE 7×24 排班系统">
  <rect width="32" height="32" rx="7" fill="#1668dc"/>
  <circle cx="16" cy="16" r="9" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M16 16V9.6" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M16 16h5.2" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="16" cy="16" r="1.7" fill="#ffffff"/>
</svg>
"""


def _in_rrect(x, y, w, h, r):
    if x < 0 or y < 0 or x >= w or y >= h:
        return False
    cx = min(max(x, r), w - r)
    cy = min(max(y, r), h - r)
    dx, dy = x - cx, y - cy
    return dx * dx + dy * dy <= r * r


def _seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def render(size):
    u = size / 32.0
    radius = 7 * u
    cx = cy = 16 * u
    R_out, R_in = 9.0 * u, (9.0 - 2.6) * u
    hand_w = 1.3 * u
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            px, py = x + 0.5, y + 0.5
            if not _in_rrect(px, py, size, size, radius):
                row += bytes((0, 0, 0, 0)); continue
            d = math.hypot(px - cx, py - cy)
            on = False
            if R_in <= d <= R_out:                                  # 钟面圆环
                on = True
            elif _seg_dist(px, py, cx, cy, cx, cy - 6.4 * u) <= hand_w:   # 时针
                on = True
            elif _seg_dist(px, py, cx, cy, cx + 5.2 * u, cy) <= hand_w:   # 分针
                on = True
            elif d <= 1.8 * u:                                     # 中心点
                on = True
            row += bytes((*(FG if on else BG), 255))
        rows.append(bytes(row))
    return rows


def png_bytes(size):
    raw = b"".join(b"\x00" + r for r in render(size))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def ico_bytes(images):
    n = len(images)
    header = struct.pack("<HHH", 0, 1, n)
    offset = 6 + 16 * n
    entries, blobs = b"", b""
    for size, png in images:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32,
                               len(png), offset + len(blobs))
        blobs += png
    return header + entries + blobs


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "favicon.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(SVG)
    print("  favicon.svg      %d B" % os.path.getsize(os.path.join(OUT, "favicon.svg")))
    with open(os.path.join(OUT, "favicon.ico"), "wb") as f:
        f.write(ico_bytes([(32, png_bytes(32)), (16, png_bytes(16))]))
    print("  favicon.ico      %d B" % os.path.getsize(os.path.join(OUT, "favicon.ico")))
    with open(os.path.join(OUT, "favicon-192.png"), "wb") as f:
        f.write(png_bytes(192))
    print("  favicon-192.png  %d B" % os.path.getsize(os.path.join(OUT, "favicon-192.png")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
