#!/usr/bin/env python3
"""Prepares the binary assets of the site: web font, studio logo, game images, share images, press zip.

Run it when art changes (or the studio name: the logo and share images carry it), then run build.py.
Standard library only; images are converted by `cwebp` and `sips`, composed by `ffmpeg`, all at low priority.
Outputs that are newer than their source are left alone: pass --force to redo everything.
"""
import math
import os
import struct
import subprocess
import sys
import zipfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from build import SITE  # noqa: E402  the studio name printed on the logo and share images

FORCE = '--force' in sys.argv

# ---------------------------------------------------------------- sources (this Mac)
ART = '/Users/math-myo/perso/games/1'
FONT = ART + '/Junkyard/Assets/Junkyard/Art/Fonts/Baloo2-ExtraBold.ttf'
FONT_LICENCE = ART + '/Junkyard/Assets/Junkyard/Art/Fonts/OFL-Baloo2.txt'
CAPTURES = ART + '/Junkyard/Captures/'

# One entry per game: where its pictures come from. Names on the right are the ones build.py refers to.
GAME_ART = {
    'junkpaws': {
        'icon': ART + '/Junkyard/Assets/Junkyard/Icon/app_icon.png',
        # Phone screenshots, 1080x2340: {output name: source}.
        'shots': {
            'en-home': CAPTURES + 'en-home.png',
            'en-level': CAPTURES + 'en-level.png',
            'en-won': CAPTURES + 'en-won.png',
            'en-places': CAPTURES + 'en-places.png',
            'en-quests': CAPTURES + 'en-missions.png',
            'en-shop': CAPTURES + 'en-shop.png',
            'en-trophies': CAPTURES + 'en-trophies.png',
            'fr-home': CAPTURES + 'home.png',
            'fr-level': CAPTURES + 'level2-start.png',
            'fr-frenzy': CAPTURES + 'level1-middle.png',
            'fr-won': CAPTURES + 'level1-won.png',
            'fr-places': CAPTURES + 'places.png',
            'fr-quests': CAPTURES + 'missions.png',
            'fr-shop': CAPTURES + 'shop.png',
            'fr-beach': CAPTURES + 'level13-start.png',
            'fr-mountain': CAPTURES + 'level16-start.png',
        },
        # Illustrations, 1024x1536.
        'posters': {
            'place-scrapyard': ART + '/art2d/posters/yard.png',
            'place-harbor': ART + '/art2d/posters/dock.png',
            'place-farm': ART + '/art2d/posters/farm.png',
            'place-garage': ART + '/art2d/posters/garage.png',
            'place-beach': ART + '/art2d/posters/beach.png',
            'place-mountain': ART + '/art2d/posters/snow.png',
        },
        # Cut-out characters, kept at their own size.
        'sprites': {
            'raccoon-wave': ART + '/art2d/sprites/rocco/07_waving-hello.png',
            'raccoon-point': ART + '/art2d/sprites/rocco/02_pointing-to-the-right.png',
            'raccoon-cheer': ART + '/art2d/sprites/rocco/03_cheering-with-both-arms-up.png',
            'raccoon-think': ART + '/art2d/sprites/rocco/04_thinking-with-a-paw-on-the-chin.png',
            'raccoon-box': ART + '/art2d/sprites/rocco/05_carrying-a-cardboard-box.png',
            'raccoon-thumb': ART + '/art2d/sprites/rocco/09_giving-a-thumbs-up.png',
            'raccoon-search': ART + '/art2d/sprites/rocco2/05_magnifying.png',
            'raccoon-sit': ART + '/art2d/sprites/rocco2/01_sitting.png',
        },
        # Share image (1200x630): colours, title, line under it, two screenshots.
        'share': {'bg': '#4a2713', 'band': '#3a1d0d', 'title': 'Junkpaws', 'title_colour': '#fff3d6',
                  'line': 'Sort the heap. Fill the bins.', 'line_colour': '#ffc145',
                  'foot': 'Coming soon on the App Store', 'shots': ['en-home', 'en-level']},
        # What goes in the press zip: (language folder, screenshot names).
        'press': {'en': ['en-home', 'en-level', 'en-won', 'en-places', 'en-quests', 'en-shop', 'en-trophies'],
                  'fr': ['fr-home', 'fr-level', 'fr-frenzy', 'fr-won', 'fr-places', 'fr-quests', 'fr-shop',
                         'fr-beach', 'fr-mountain']},
    },
}

# Studio colours (the same as in assets/site.css).
INK, SEA, FOAM, SAND, SUN = '#0e2f3a', '#1f8a84', '#63c7b8', '#f7ecd3', '#f6b73c'
TILE_ON_DARK = '#1a4b59'   # the tile of the mark where the page itself is ink


# ---------------------------------------------------------------- small tools
def stale(out, *sources):
    """Whether `out` has to be made again."""
    if FORCE or not os.path.exists(out):
        return True
    return any(os.path.getmtime(s) > os.path.getmtime(out) for s in sources)


def run(*cmd):
    subprocess.run(('nice', '-n', '19') + cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def out_path(*parts):
    path = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def webp(src, out, width=None, quality=80):
    if not stale(out, src):
        return
    cmd = ['cwebp', '-quiet', '-q', str(quality), '-m', '6', '-alpha_q', '95']
    if width:
        cmd += ['-resize', str(width), '0']
    run(*cmd, src, '-o', out)


def rgb(colour):
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


# ---------------------------------------------------------------- TrueType reading, subsetting, WOFF
class Font:
    def __init__(self, path):
        self.data = d = open(path, 'rb').read()
        self.tables = {}
        for i in range(struct.unpack('>H', d[4:6])[0]):
            tag, _, off, length = struct.unpack('>4sIII', d[12 + 16 * i:28 + 16 * i])
            self.tables[tag.decode()] = d[off:off + length]
        head, maxp, hhea = self.tables['head'], self.tables['maxp'], self.tables['hhea']
        self.units = struct.unpack('>H', head[18:20])[0]
        self.count = struct.unpack('>H', maxp[4:6])[0]
        long_loca = struct.unpack('>h', head[50:52])[0]
        loca = self.tables['loca']
        if long_loca:
            self.loca = struct.unpack('>%dI' % (self.count + 1), loca[:4 * (self.count + 1)])
        else:
            self.loca = [2 * v for v in struct.unpack('>%dH' % (self.count + 1), loca[:2 * (self.count + 1)])]
        metrics = struct.unpack('>H', hhea[34:36])[0]
        hmtx = self.tables['hmtx']
        self.advances = [struct.unpack('>H', hmtx[4 * i:4 * i + 2])[0] for i in range(metrics)]
        self.cmap = self._cmap()

    def _cmap(self):
        t = self.tables['cmap']
        chars = {}
        for i in range(struct.unpack('>H', t[2:4])[0]):
            platform, encoding, off = struct.unpack('>HHI', t[4 + 8 * i:12 + 8 * i])
            if (platform, encoding) != (3, 1) or struct.unpack('>H', t[off:off + 2])[0] != 4:
                continue
            seg = struct.unpack('>H', t[off + 6:off + 8])[0] // 2
            ends = struct.unpack('>%dH' % seg, t[off + 14:off + 14 + 2 * seg])
            p = off + 16 + 2 * seg
            starts = struct.unpack('>%dH' % seg, t[p:p + 2 * seg])
            deltas = struct.unpack('>%dH' % seg, t[p + 2 * seg:p + 4 * seg])
            ranges_at = p + 4 * seg
            ranges = struct.unpack('>%dH' % seg, t[ranges_at:ranges_at + 2 * seg])
            for s in range(seg):
                for code in range(starts[s], ends[s] + 1):
                    if code == 0xFFFF:
                        continue
                    if ranges[s]:
                        at = ranges_at + 2 * s + ranges[s] + 2 * (code - starts[s])
                        glyph = struct.unpack('>H', t[at:at + 2])[0]
                        glyph = (glyph + deltas[s]) & 0xFFFF if glyph else 0
                    else:
                        glyph = (code + deltas[s]) & 0xFFFF
                    if glyph:
                        chars[code] = glyph
        return chars

    def glyph_data(self, glyph):
        return self.tables['glyf'][self.loca[glyph]:self.loca[glyph + 1]]

    def components(self, glyph):
        """(glyph, dx, dy, 2x2 matrix) of each part of a composite glyph; empty for a simple one."""
        g = self.glyph_data(glyph)
        if len(g) < 10 or struct.unpack('>h', g[:2])[0] >= 0:
            return []
        parts, p = [], 10
        while True:
            flags, part = struct.unpack('>HH', g[p:p + 4])
            p += 4
            if flags & 1:
                dx, dy = struct.unpack('>hh', g[p:p + 4])
                p += 4
            else:
                dx, dy = struct.unpack('>bb', g[p:p + 2])
                p += 2
            a, b, c, e = 1.0, 0.0, 0.0, 1.0
            if flags & 8:
                a = e = struct.unpack('>h', g[p:p + 2])[0] / 16384
                p += 2
            elif flags & 0x40:
                a, e = (v / 16384 for v in struct.unpack('>hh', g[p:p + 4]))
                p += 4
            elif flags & 0x80:
                a, b, c, e = (v / 16384 for v in struct.unpack('>hhhh', g[p:p + 8]))
                p += 8
            parts.append((part, dx, dy, (a, b, c, e)))
            if not flags & 0x20:
                return parts

    def outline(self, glyph):
        """Contours of a glyph as polylines in font units, y up."""
        g = self.glyph_data(glyph)
        if len(g) < 10:
            return []
        contours_count = struct.unpack('>h', g[:2])[0]
        if contours_count < 0:
            lines = []
            for part, dx, dy, (a, b, c, e) in self.components(glyph):
                for line in self.outline(part):
                    lines.append([(a * x + c * y + dx, b * x + e * y + dy) for x, y in line])
            return lines
        ends = struct.unpack('>%dH' % contours_count, g[10:10 + 2 * contours_count])
        p = 10 + 2 * contours_count
        p += 2 + struct.unpack('>H', g[p:p + 2])[0]
        total = ends[-1] + 1
        flags = []
        while len(flags) < total:
            flag = g[p]
            p += 1
            flags.append(flag)
            if flag & 8:
                flags.extend([flag] * g[p])
                p += 1
        coords = []
        for short, same, size in ((2, 16, 1), (4, 32, 1)):
            value, axis = 0, []
            for flag in flags:
                if flag & short:
                    step = g[p]
                    p += 1
                    value += step if flag & same else -step
                elif not flag & same:
                    value += struct.unpack('>h', g[p:p + 2])[0]
                    p += 2
                axis.append(value)
            coords.append(axis)
        lines, start = [], 0
        for end in ends:
            pts = [(coords[0][i], coords[1][i], flags[i] & 1) for i in range(start, end + 1)]
            start = end + 1
            lines.append(flatten(pts))
        return lines

    def text(self, string, size, x, baseline):
        """Polylines of a line of text in pixels (y down), and the x where it ends."""
        scale, lines = size / self.units, []
        for char in string:
            glyph = self.cmap.get(ord(char), 0)
            for line in self.outline(glyph):
                lines.append([(x + px * scale, baseline - py * scale) for px, py in line])
            x += self.advances[min(glyph, len(self.advances) - 1)] * scale
        return lines, x

    def width(self, string, size):
        return self.text(string, size, 0, 0)[1]

    def subset(self, chars):
        """A TrueType file that keeps the outlines of `chars` only (glyph numbers unchanged, kerning kept)."""
        keep, todo = {0}, [self.cmap[c] for c in chars if c in self.cmap]
        while todo:
            glyph = todo.pop()
            if glyph not in keep:
                keep.add(glyph)
                todo.extend(part[0] for part in self.components(glyph))
        glyf, loca = bytearray(), [0]
        for glyph in range(self.count):
            if glyph in keep:
                glyf += self.glyph_data(glyph)
                glyf += b'\0' * (-len(glyf) % 4)
            loca.append(len(glyf))
        tables = {tag: data for tag, data in self.tables.items() if tag not in ('GSUB', 'STAT', 'post', 'cmap')}
        tables['glyf'] = bytes(glyf)
        tables['loca'] = struct.pack('>%dI' % len(loca), *loca)
        head = bytearray(tables['head'])
        head[8:12] = b'\0\0\0\0'
        head[50:52] = struct.pack('>h', 1)
        tables['head'] = bytes(head)
        tables['post'] = struct.pack('>I', 0x00030000) + self.tables['post'][4:32]
        tables['cmap'] = cmap_table({c: self.cmap[c] for c in chars if c in self.cmap})
        return sfnt(tables)


def flatten(pts, steps=8):
    """A TrueType contour (x, y, on-curve) as a closed polyline."""
    if not pts:
        return []
    if not pts[0][2]:
        if pts[-1][2]:
            pts = pts[-1:] + pts[:-1]
        else:
            pts = [((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2, 1)] + pts
    out, n = [(pts[0][0], pts[0][1])], len(pts)
    i = 1
    while i <= n:
        x, y, on = pts[i % n]
        if on:
            out.append((x, y))
            i += 1
            continue
        nx, ny, non = pts[(i + 1) % n]
        if not non:
            nx, ny = (x + nx) / 2, (y + ny) / 2
        x0, y0 = out[-1]
        for s in range(1, steps + 1):
            t = s / steps
            out.append(((1 - t) ** 2 * x0 + 2 * t * (1 - t) * x + t * t * nx,
                        (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y + t * t * ny))
        i += 2 if non else 1
    return out


def cmap_table(chars):
    """A format 4 cmap with one segment per character."""
    codes = sorted(c for c in chars if c < 0xFFFF)
    seg = len(codes) + 1
    search = 2 * 2 ** int(math.log2(seg))
    body = struct.pack('>HHHH', seg * 2, search, int(math.log2(seg)), seg * 2 - search)
    body += struct.pack('>%dH' % seg, *codes, 0xFFFF) + b'\0\0'
    body += struct.pack('>%dH' % seg, *codes, 0xFFFF)
    body += struct.pack('>%dH' % seg, *[(chars[c] - c) & 0xFFFF for c in codes], 1)
    body += struct.pack('>%dH' % seg, *[0] * seg)
    sub = struct.pack('>HHH', 4, 6 + len(body), 0) + body
    return struct.pack('>HHHHI', 0, 1, 3, 1, 12) + sub


def checksum(data):
    data += b'\0' * (-len(data) % 4)
    return sum(struct.unpack('>%dI' % (len(data) // 4), data)) & 0xFFFFFFFF


def sfnt(tables):
    tags = sorted(tables)
    n = len(tags)
    power = 2 ** int(math.log2(n))
    header = struct.pack('>IHHHH', 0x00010000, n, power * 16, int(math.log2(power)), n * 16 - power * 16)
    offset, records, body = 12 + 16 * n, b'', b''
    for tag in tags:
        data = tables[tag]
        records += struct.pack('>4sIII', tag.encode(), checksum(data), offset, len(data))
        padded = data + b'\0' * (-len(data) % 4)
        body += padded
        offset += len(padded)
    font = bytearray(header + records + body)
    at = 12 + 16 * n + sum(len(tables[t]) + (-len(tables[t]) % 4) for t in tags if t < 'head') + 8
    font[at:at + 4] = struct.pack('>I', (0xB1B0AFBA - checksum(bytes(font))) & 0xFFFFFFFF)
    return bytes(font)


def woff(ttf):
    """WOFF 1.0: the same tables, each compressed with zlib."""
    n = struct.unpack('>H', ttf[4:6])[0]
    entries, body, offset = b'', b'', 44 + 20 * n
    for i in range(n):
        tag, check, off, length = struct.unpack('>4sIII', ttf[12 + 16 * i:28 + 16 * i])
        data = ttf[off:off + length]
        packed = zlib.compress(data, 9)
        if len(packed) >= length:
            packed = data
        entries += struct.pack('>4sIIII', tag, offset, len(packed), length, check)
        packed += b'\0' * (-len(packed) % 4)
        body += packed
        offset += len(packed)
    header = struct.pack('>4sIIHHIHHIIIII', b'wOFF', 0x00010000, offset, n, 0, len(ttf), 1, 0, 0, 0, 0, 0, 0)
    return header + entries + body


# ---------------------------------------------------------------- drawing
class Canvas:
    """An RGBA picture filled with anti-aliased polygons."""

    def __init__(self, width, height, colour=None):
        self.w, self.h = width, height
        pixel = bytes(rgb(colour)) + b'\xff' if colour else b'\0\0\0\0'
        self.rows = [bytearray(pixel * width) for _ in range(height)]

    def fill(self, lines, colour, opacity=1.0, erase=False, sub=4):
        """Fills closed polylines (non-zero winding). `erase` makes the area transparent instead."""
        edges = []
        for line in lines:
            for (x0, y0), (x1, y1) in zip(line, line[1:] + line[:1]):
                if y0 != y1:
                    edges.append((min(y0, y1), max(y0, y1), x0, y0, (x1 - x0) / (y1 - y0), 1 if y1 > y0 else -1))
        if not edges:
            return
        edges.sort()
        top = max(0, int(min(e[0] for e in edges)))
        bottom = min(self.h, int(max(e[1] for e in edges)) + 1)
        r, g, b = rgb(colour) if colour else (0, 0, 0)
        width = self.w
        for row in range(top, bottom):
            near = [e for e in edges if e[0] < row + 1 and e[1] > row]
            if not near:
                continue
            cover = [0.0] * (width + 1)
            lo, hi = width, 0
            for k in range(sub):
                y = row + (k + 0.5) / sub
                hits = sorted((e[2] + (y - e[3]) * e[4], e[5]) for e in near if e[0] <= y < e[1])
                winding, start = 0, 0.0
                for x, direction in hits:
                    if winding == 0:
                        start = x
                    winding += direction
                    if winding == 0:
                        a, z = max(0.0, start), min(float(width), x)
                        if z <= a:
                            continue
                        ia, iz = int(a), int(z)
                        if ia == iz:
                            cover[ia] += z - a
                        else:
                            cover[ia] += ia + 1 - a
                            for px in range(ia + 1, iz):
                                cover[px] += 1.0
                            cover[iz] += z - iz
                        lo, hi = min(lo, ia), max(hi, iz)
            line = self.rows[row]
            for px in range(lo, min(hi + 1, width)):
                amount = cover[px] / sub * opacity
                if amount <= 0:
                    continue
                amount = min(1.0, amount)
                at = px * 4
                if erase:
                    line[at + 3] = int(line[at + 3] * (1 - amount) + 0.5)
                    continue
                under = line[at + 3] / 255
                alpha = amount + under * (1 - amount)
                for channel, value in ((0, r), (1, g), (2, b)):
                    line[at + channel] = int((value * amount + line[at + channel] * under * (1 - amount)) / alpha + 0.5)
                line[at + 3] = int(alpha * 255 + 0.5)

    def png(self, path):
        raw = b''.join(b'\0' + bytes(row) for row in self.rows)

        def chunk(kind, data):
            return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
        with open(path, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 6, 0, 0, 0))
                    + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

    def paste(self, other, x, y):
        """Lays another canvas over this one."""
        for j, source in enumerate(other.rows):
            if not 0 <= y + j < self.h:
                continue
            line = self.rows[y + j]
            for i in range(max(0, -x), min(other.w, self.w - x)):
                amount = source[i * 4 + 3] / 255
                if amount <= 0:
                    continue
                at = (x + i) * 4
                under = line[at + 3] / 255
                alpha = amount + under * (1 - amount)
                for channel in range(3):
                    line[at + channel] = int((source[i * 4 + channel] * amount
                                              + line[at + channel] * under * (1 - amount)) / alpha + 0.5)
                line[at + 3] = int(alpha * 255 + 0.5)


def circle(cx, cy, radius, n=72):
    return [(cx + radius * math.cos(2 * math.pi * i / n), cy + radius * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def rounded(x, y, w, h, radius, n=12):
    pts = []
    for cx, cy, start in ((x + w - radius, y + radius, -90), (x + w - radius, y + h - radius, 0),
                          (x + radius, y + h - radius, 90), (x + radius, y + radius, 180)):
        for i in range(n + 1):
            angle = math.radians(start + 90 * i / n)
            pts.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return pts


def wave(left, right, y, height, bottom, length, phase=0.0, step=1.0):
    """A band whose top edge is a sine wave, down to `bottom`."""
    n = int((right - left) / step)
    top = [(left + (right - left) * i / n,
            y + height * math.sin(2 * math.pi * ((right - left) * i / n) / length + phase)) for i in range(n + 1)]
    return top + [(right, bottom), (left, bottom)]


# ---------------------------------------------------------------- the studio mark
def mark_shapes():
    """The mark in a 100x100 box: (polyline, colour) from back to front. An island, its sun, the sea."""
    island = [(8.0, 100.0)]
    for i in range(0, 169):
        x = 8 + i * 0.5
        island.append((x, 71 - 33 * math.exp(-((x - 41) / 13.5) ** 2) - 15 * math.exp(-((x - 64) / 9.5) ** 2)))
    island.append((92.0, 100.0))
    return [
        (circle(71, 27, 10.5), SUN),
        (island, SAND),
        (wave(0, 100, 71, 2.2, 100, 25, 0.6, 0.5), SEA),
        (wave(0, 100, 83, 2.0, 100, 25, 2.4, 0.5), FOAM),
        (wave(0, 100, 88, 2.0, 100, 25, 2.4, 0.5), SEA),
    ]


def mark(size, radius=22.0, tile=INK):
    """The mark as a square canvas; radius 0 gives a full square (for icons the system rounds itself)."""
    canvas, s = Canvas(size, size, tile), size / 100
    for line, colour in mark_shapes():
        canvas.fill([[(px * s, py * s) for px, py in line]], colour)
    if radius:  # cut the corners: an outer square one way round, the rounded tile the other way
        outside = [(-2, -2), (-2, size + 2), (size + 2, size + 2), (size + 2, -2)]
        canvas.fill([outside, rounded(0, 0, size, size, radius * s)], None, erase=True)
    return canvas


def mark_svg(tile=INK, radius=22):
    def path(line):
        return 'M' + 'L'.join('%s %s' % (round(px, 2), round(py, 2)) for px, py in line) + 'Z'
    shapes = ''.join('<path fill="%s" d="%s"/>' % (colour, path(line)) for line, colour in mark_shapes())
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><clipPath id="t">'
            '<rect width="100" height="100" rx="%d"/></clipPath><g clip-path="url(#t)">'
            '<rect width="100" height="100" fill="%s"/>%s</g></svg>\n' % (radius, tile, shapes))


def ico(png_path, out):
    data = open(png_path, 'rb').read()
    with open(out, 'wb') as f:
        f.write(struct.pack('<HHH', 0, 1, 1) + struct.pack('<BBBBHHII', 32, 32, 0, 0, 1, 32, len(data), 22) + data)


# ---------------------------------------------------------------- steps
def make_font(font):
    out = out_path('assets', 'fonts', 'baloo2-extrabold-latin.woff')
    if stale(out, FONT, __file__):
        wanted = list(range(0x20, 0x7F)) + list(range(0xA0, 0x180)) + [
            0x2013, 0x2014, 0x2018, 0x2019, 0x201A, 0x201C, 0x201D, 0x201E, 0x2022, 0x2026, 0x2039, 0x203A, 0x20AC]
        with open(out, 'wb') as f:
            f.write(woff(font.subset(wanted)))
    licence = out_path('assets', 'fonts', 'OFL-Baloo2.txt')
    if stale(licence, FONT_LICENCE):
        with open(licence, 'wb') as f:
            f.write(open(FONT_LICENCE, 'rb').read())


def make_brand(font):
    brand = lambda name: out_path('assets', 'brand', name)  # noqa: E731
    for path, tile in ((brand('mark.svg'), INK), (brand('mark-on-dark.svg'), TILE_ON_DARK),
                       (out_path('favicon.svg'), INK)):
        with open(path, 'w') as f:
            f.write(mark_svg(tile))
    for path, size, radius in ((brand('favicon-32.png'), 32, 22), (brand('icon-192.png'), 192, 0),
                               (brand('icon-512.png'), 512, 0), (brand('mark-512.png'), 512, 22),
                               (out_path('apple-touch-icon.png'), 180, 0)):
        if stale(path, __file__):
            mark(size, radius).png(path)
    ico(brand('favicon-32.png'), out_path('favicon.ico'))
    # The logo with the name, on light and on dark, for the press page.
    for name, colour in (('logo-dark-text.png', INK), ('logo-light-text.png', SAND)):
        if stale(brand(name), __file__, os.path.join(ROOT, 'build.py')):
            size = 150
            width = int(200 + font.width(SITE['name'], size) + 30)
            canvas = Canvas(width, 220)
            canvas.paste(mark(180), 20, 20)
            canvas.fill(font.text(SITE['name'], size, 232, 160)[0], colour)
            canvas.png(brand(name))
    # The studio screen the games open on, mark over name, drawn for an ink background. Each game copies it
    # (Junkyard: Assets/Junkyard/Resources/StudioLogo.png) and shows it on INK, the colour of its launch screen.
    path = brand('logo-splash.png')
    if stale(path, __file__, os.path.join(ROOT, 'build.py')):
        size, tile = 170, 420
        text = font.width(SITE['name'], size)
        width = int(max(tile, text) + 40)
        canvas = Canvas(width, tile + 220)
        canvas.paste(mark(tile, tile=TILE_ON_DARK), (width - tile) // 2, 0)
        canvas.fill(font.text(SITE['name'], size, (width - text) / 2, tile + 190)[0], SAND)
        canvas.png(path)


def phone(canvas, x, y, w, h, colour='#1a1410'):
    """A phone frame with a hole where the screenshot shows through."""
    canvas.fill([rounded(x - 9, y - 9, w + 18, h + 18, 34)], '#000000', 0.25)
    canvas.fill([rounded(x - 7, y - 7, w + 14, h + 14, 32)], colour)
    canvas.fill([rounded(x, y, w, h, 25)], None, erase=True)


def make_game(slug, art, font):
    place = lambda name: out_path('assets', 'games', slug, name)  # noqa: E731
    press = lambda name: out_path('press', slug, name)  # noqa: E731
    for size in (128, 256, 512):
        webp(art['icon'], place('icon-%d.webp' % size), size, 86)
    if stale(press('icon-1024.png'), art['icon']):
        with open(press('icon-1024.png'), 'wb') as f:
            f.write(open(art['icon'], 'rb').read())
    for name, src in art['shots'].items():
        webp(src, place('%s-400.webp' % name), 400, 78)
        webp(src, place('%s-800.webp' % name), 800, 76)
        if stale(press(name + '.jpg'), src):
            run('sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '80', src, '--out', press(name + '.jpg'))
    for name, src in art['posters'].items():
        webp(src, place('%s-400.webp' % name), 400, 78)
        webp(src, place('%s-800.webp' % name), 800, 76)
    for name, src in art['sprites'].items():
        webp(src, place(name + '.webp'), None, 84)
    share = art['share']

    def draw(canvas):
        canvas.fill([rounded(64, 70, 150, 150, 34)], None, erase=True)  # the icon shows through
        size = 118
        while font.width(share['title'], size) > 520:
            size -= 4
        canvas.fill(font.text(share['title'], size, 64, 350)[0], share['title_colour'])
        canvas.fill(font.text(share['line'], 37, 66, 414)[0], share['line_colour'])
        canvas.fill(font.text(share['foot'], 27, 66, 520)[0], share['title_colour'], 0.85)
    shots = [art['shots'][name] for name in share['shots']]
    share_image(place('share.jpg'), share['bg'], share['band'], shots, draw, [(art['icon'], 64, 70, 150, 150)])
    zip_path = press('%s-press-kit.zip' % slug)
    files = [(press('icon-1024.png'), 'icon-1024.png')]
    for lang, names in art['press'].items():
        files += [(press(name + '.jpg'), 'screenshots-%s/%s.jpg' % (lang, name)) for name in names]
    if stale(zip_path, *[path for path, _ in files]):
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_STORED) as z:
            for path, name in files:
                z.write(path, '%s-press-kit/%s' % (slug, name))


def share_image(out, bg, band, shots, draw, under=()):
    """1200x630: two screenshots on the right (and the `under` pictures) seen through holes in a drawn layer."""
    if not stale(out, __file__, os.path.join(ROOT, 'build.py'), *shots):
        return
    canvas = Canvas(1200, 630, bg)
    canvas.fill([wave(0, 1200, 560, 7, 630, 150, 0.0, 4)], band)
    spots = ((660, 64, 252, 546), (930, 104, 252, 546))
    for x, y, w, h in spots:
        phone(canvas, x, y, w, h)
    draw(canvas)
    layer = out_path('.work', 'share-layer.png')
    canvas.png(layer)
    pictures = list(under) + [(shot,) + spot for shot, spot in zip(shots, spots)]
    cmd, graph, last = ['ffmpeg', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=1200x630'], '', '0'
    for i, (src, x, y, w, h) in enumerate(pictures):
        cmd += ['-i', src]
        graph += '[%d]scale=%d:%d[s%d];[%s][s%d]overlay=%d:%d[o%d];' % (i + 1, w, h, i, last, i, x, y, i)
        last = 'o%d' % i
    cmd += ['-i', layer]
    graph += '[%s][%d]overlay=0:0' % (last, len(pictures) + 1)
    run(*cmd, '-filter_complex', graph, '-frames:v', '1', '-q:v', '3', out)
    os.remove(layer)


def make_site_share(font):
    """The share image of the studio pages: mark, name, tagline, the first game's screenshots."""
    art = GAME_ART['junkpaws']
    shots = [art['shots'][name] for name in art['share']['shots']]

    def draw(canvas):
        canvas.paste(mark(132, tile=TILE_ON_DARK), 64, 70)
        size = 112
        while font.width(SITE['name'], size) > 540:
            size -= 4
        canvas.fill(font.text(SITE['name'], size, 62, 340)[0], SAND)
        line, small = SITE['tagline']['en'], 37
        while font.width(line, small) > 550:
            small -= 1
        canvas.fill(font.text(line, small, 66, 404)[0], SUN)
        host = SITE['base_url'].split('//')[1].strip('/')
        canvas.fill(font.text(host, 27, 66, 520)[0], SAND, 0.8)
    share_image(out_path('assets', 'brand', 'share.jpg'), INK, '#0a242d', shots, draw)


def main():
    font = Font(FONT)
    make_font(font)
    make_brand(font)
    for slug, art in GAME_ART.items():
        make_game(slug, art, font)
    make_site_share(font)
    work = os.path.join(ROOT, '.work')
    if os.path.isdir(work) and not os.listdir(work):
        os.rmdir(work)


if __name__ == '__main__':
    main()
