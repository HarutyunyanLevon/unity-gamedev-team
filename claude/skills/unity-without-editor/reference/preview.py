"""Draws the UI of a prefab or scene roughly as Unity would, without Unity: places, 9-slices, fills, text sizes, layout groups. Needs Pillow.
   python preview.py <project> <file.prefab|.unity> <out.png> [width x height, such as 1080x2400]
For looking only. Not drawn: sprites in the world, nested prefabs, masks, grids, control-child-size of layout groups (it says what it left out).
Sizes that code sets at the start are not in the file either, nor is the font's exact width: Unity's own screenshot has the last word."""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from uyaml import Project, docs

project, file, out = Project(sys.argv[1]), sys.argv[2], sys.argv[3]
W, H = map(int, (sys.argv[4:] or ['1080x1920'])[0].split('x'))
D = docs(Path(file).read_text('utf8') if Path(file).exists() else project.read(file)); left_out, cache, roots = {}, {}, []
D = {i: d for i, d in D.items() if d[0] != 224 or 'm_AnchorMin' in d[1]}  # without those that only stand for a part of a nested prefab

def field(d, k, default=''):
    m = re.search(rf'^  {k}: ?(.*)$', d, re.M); return m[1] if m else default
def nums(d, k, default=(0,)):
    v = [float(x) for x in re.findall(r'(?:[xyzwrgba]: |^)(-?[\d.]+(?:e-?\d+)?)', field(d, k))]; return v or list(default)
def link(d, k): m = re.search(r'fileID: (-?\d+)', field(d, k)); return m[1] if m else '0'
def guid(d, k): m = re.search(r'guid: (\w+)', field(d, k)); return m and project.paths.get(m[1])
def kind(i):
    m = re.search(r'm_Script: \{fileID: 11500000,\s+guid: (\w+)', D[i][1])
    return Path(project.paths.get(m[1], '?')).stem if m else D[i][1].split(':')[0]
def skip(what): left_out[what] = left_out.get(what, 0) + 1
def comps(rt):
    go = D[link(D[rt][1], 'm_GameObject')][1]
    return {kind(i): D[i][1] for i in re.findall(r'component: \{fileID: (-?\d+)', go) if i in D}
def shown(rt): return field(D[link(D[rt][1], 'm_GameObject')][1], 'm_IsActive') != '0'
def kids(rt): m = re.search(r'm_Children:\n((?:  - .*\n)*)', D[rt][1]); return [i for i in re.findall(r'fileID: (-?\d+)', m[1]) if i in D and 'm_AnchorMin' in D[i][1]] if m else []

def sprite(path):
    if path not in cache:
        meta = project.read(path + '.meta'); g = lambda k, n: (re.search(rf'{k}: \{{?(?:x: )?([\d.]+)', meta) or [0, n])[1]
        b = re.search(r'spriteBorder: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+), w: ([\d.]+)', meta)
        cache[path] = Image.open(project.root / path).convert('RGBA'), [float(x) for x in b.groups()] if b else [0] * 4, float(g('spritePixelsToUnits', 100))
        if re.search(r'spriteMode: 2', meta): skip('sprite sheets drawn whole')
    return cache[path]
def sliced(im, border, w, h, k):
    l, b, r, t = [x * k for x in border]; f = min(1, w / max(1, l + r), h / max(1, t + b)); L, B, R, T = [int(x) for x in border]; l, b, r, t = [round(x * f) for x in (l, b, r, t)]
    o = Image.new('RGBA', (w, h)); iw, ih = im.size
    for x0, x1, X0, X1 in ((0, L, 0, l), (L, iw - R, l, w - r), (iw - R, iw, w - r, w)):
        for y0, y1, Y0, Y1 in ((0, T, 0, t), (T, ih - B, t, h - b), (ih - B, ih, h - b, h)):
            if x1 > x0 and y1 > y0 and X1 > X0 and Y1 > Y0: o.paste(im.crop((x0, y0, x1, y1)).resize((X1 - X0, Y1 - Y0)), (X0, Y0))
    return o

def picture(cv, d, x, y, w, h, unit, flip):
    if w < 1 or h < 1: return
    path, how, tint = guid(d, 'm_Sprite'), field(d, 'm_Type'), nums(d, 'm_Color', (1, 1, 1, 1))
    if not path: im = Image.new('RGBA', (w, h), (255,) * 4)
    else:
        im, border, ppu = sprite(path)
        if how == '1' and any(border): im = sliced(im, border, w, h, unit * 100 / ppu / (nums(d, 'm_PixelsPerUnitMultiplier', (1,))[0] or 1))
        else:
            if field(d, 'm_PreserveAspect') == '1': k = min(w / im.width, h / im.height); x += (w - im.width * k) / 2; y += (h - im.height * k) / 2; w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
            im = im.resize((w, h), Image.LANCZOS)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = Image.merge('RGBA', [c.point(lambda v, k=k: int(v * k)) for c, k in zip(im.split(), tint)])
    if how == '3' and field(d, 'm_FillMethod') in '01':  # filled from the left or from below, or the other way
        f, from_end = nums(d, 'm_FillAmount', (1,))[0], field(d, 'm_FillOrigin') == '1'; a, b = (1 - f, 1) if from_end else (0, f)
        keep = (int(w * a), 0, int(w * b), h) if field(d, 'm_FillMethod') == '0' else (0, int(h * (1 - b)), w, int(h * (1 - a)))
        part = Image.new('RGBA', im.size); part.paste(im.crop(keep), keep[:2]); im = part
    layer = Image.new('RGBA', cv.size); layer.paste(im, (round(x), round(y))); cv.alpha_composite(layer)

def font(d, size):
    try: g = re.search(r'm_SourceFontFileGUID: (\w+)', project.read(guid(d, 'm_fontAsset')))[1]; return ImageFont.truetype(str(project.root / project.paths[g]), max(4, round(size)))
    except (KeyError, TypeError, OSError, StopIteration): skip('texts in another font'); return ImageFont.load_default(max(4, round(size)))
def words(cv, d, x, y, w, h, unit, name):
    t = field(d, 'm_text'); t = re.sub(r'<[^>]+>', '', t[1:-1].replace('\\n', '\n').replace('\\"', '"') if t[:1] == '"' else t[1:-1] if t[:1] == "'" else t)
    if not t: return
    size, least = nums(d, 'm_fontSize')[0], nums(d, 'm_fontSizeMin')[0] if field(d, 'm_enableAutoSizing') == '1' else None
    if least is not None: size = nums(d, 'm_fontSizeMax', (size,))[0]
    wrap = field(d, 'm_TextWrappingMode', field(d, 'm_enableWordWrapping', '1')) != '0'
    while True:
        f, lines = font(d, size * unit), []
        for row in t.split('\n'):
            lines.append('')
            for word in row.split(' '):
                longer = f'{lines[-1]} {word}'.strip()
                if lines[-1] and wrap and f.getlength(longer) > w: lines.append(word)
                else: lines[-1] = longer
        step = size * unit * 1.05; wide = max(map(f.getlength, lines))
        if least is None or size <= least or (wide <= w and step * len(lines) <= h * 1.1): break
        size -= 1
    if wide > w + 1 or step * len(lines) > h * 1.2: print(f'TEXT DOES NOT FIT: {name}: {t[:60]!r}')
    side, col = field(d, 'm_HorizontalAlignment', '2'), tuple(int(255 * c) for c in nums(d, 'm_fontColor', (1, 1, 1, 1)))
    X, anchor = (x, 'lm') if side == '1' else (x + w, 'rm') if side == '4' else (x + w / 2, 'mm')
    for i, l in enumerate(lines): ImageDraw.Draw(cv).text((X, y + h / 2 + (i - (len(lines) - 1) / 2) * step), l, font=f, fill=col, anchor=anchor)

def size_of(rt): return [a * b for a, b in zip(nums(D[rt][1], 'm_SizeDelta'), nums(D[rt][1], 'm_LocalScale'))]
def row(rt, c, w, h):
    """Places that a horizontal or vertical layout group gives its children, and its own length."""
    g = c.get('HorizontalLayoutGroup') or c.get('VerticalLayoutGroup'); tall = 'VerticalLayoutGroup' in c
    if not g: return {}, None
    if '1' in (field(g, 'm_ChildControlWidth'), field(g, 'm_ChildControlHeight')): skip('layout groups that size their children')
    pad = {k: float((re.search(rf'm_{k}: (-?\d+)', g) or [0, 0])[1]) for k in ('Left', 'Right', 'Top', 'Bottom')}; a, b = (pad['Top'], pad['Bottom']) if tall else (pad['Left'], pad['Right'])
    some = [k for k in kids(rt) if shown(k) and field(comps(k).get('LayoutElement', ''), 'm_IgnoreLayout') != '1']; sizes = [size_of(k)[tall] for k in some]; space = nums(g, 'm_Spacing')[0]
    total = sum(sizes) + space * max(0, len(some) - 1); al = int(field(g, 'm_ChildAlignment', '4') or 4); part = (al // 3 if tall else al % 3) / 2
    if 'ContentSizeFitter' in c and field(c['ContentSizeFitter'], 'm_VerticalFit' if tall else 'm_HorizontalFit') == '2': length = total + a + b
    else: length = None
    pos = a + ((length or (h if tall else w)) - a - b - total) * part; places = {}
    for k, s in zip(some, sizes): places[k] = (0, (length or h) / 2 - pos - s / 2) if tall else (pos + s / 2 - (length or w) / 2, 0); pos += s + space
    return places, length

def draw(cv, rt, x, y, w, h, scale, place=None, flip=False):
    """x, y = middle of the parent on the canvas (y up), w, h its size in its own units."""
    if not shown(rt): return
    d, c = D[rt][1], comps(rt); lo, hi, at, size, pivot, s = (nums(d, k) for k in ('m_AnchorMin', 'm_AnchorMax', 'm_AnchoredPosition', 'm_SizeDelta', 'm_Pivot', 'm_LocalScale'))
    if 'SafeArea' in c: lo, hi, at, size = (0, 0), (1, 1), (0, 0), (0, 0)  # uGUI sets it at the start; no notch here
    if 'Canvas' in c and rt in roots: mw, mh, mx, my, s = w, h, 0, 0, [1, 1]
    else:
        mw, mh = [(hi[i] - lo[i]) * (w, h)[i] + size[i] for i in (0, 1)]
        places, length = row(rt, c, mw, mh)
        if length: mw, mh = (mw, length) if 'VerticalLayoutGroup' in c else (length, mh)
        mx, my = [(lo[i] + (hi[i] - lo[i]) * pivot[i] - .5) * (w, h)[i] + at[i] + (.5 - pivot[i]) * (mw, mh)[i] * s[i] for i in (0, 1)]
        if place: mx, my = place
    x, y, scale, flip = x + mx * scale[0], y + my * scale[1], (scale[0] * abs(s[0]), scale[1] * abs(s[1])), flip != (s[0] < 0)
    places, _ = row(rt, c, mw, mh); pw, ph = mw * scale[0], mh * scale[1]; box = W / 2 + x - pw / 2, H / 2 - y - ph / 2
    for name, body in c.items():
        if name in ('Image', 'TextMeshProUGUI') and field(body, 'm_Enabled') == '0': continue
        if name == 'Image': picture(cv, body, *box, round(pw), round(ph), scale[0], flip)
        elif name == 'TextMeshProUGUI': words(cv, body, *box, pw, ph, scale[1], field(D[link(d, 'm_GameObject')][1], 'm_Name'))
        elif name in ('RawImage', 'GridLayoutGroup', 'Mask', 'RectMask2D', 'Text'): skip(name)
    for k in kids(rt): draw(cv, k, x, y, mw, mh, scale, places.get(k), flip)

def main():
    scaler = next((b for i, (n, b) in D.items() if n == 114 and 'm_ReferenceResolution' in b), ''); rw, rh = nums(scaler, 'm_ReferenceResolution', (1080, 1920))
    match = nums(scaler, 'm_MatchWidthOrHeight', (0,))[0]; mode = field(scaler, 'm_ScreenMatchMode', '1')
    k = min(W / rw, H / rh) if mode == '1' else max(W / rw, H / rh) if mode == '2' else (W / rw) ** (1 - match) * (H / rh) ** match
    cv = Image.new('RGBA', (W, H), (70, 70, 80, 255)); parents = {i: link(b, 'm_Father') for i, (n, b) in D.items() if n == 224}
    roots[:] = [i for i, f in parents.items() if f == '0']
    for r in roots: draw(cv, r, 0, 0, W / k, H / k, (k, k))
    if n := sum(k == 1001 for k, _ in D.values()): left_out['nested prefabs'] = n
    if n := sum(k == 212 for k, _ in D.values()): left_out['sprites in the world'] = n
    cv.convert('RGB').save(out); print(f'{out}: {len(roots)} roots, {len(parents)} rects', 'left out: ' + ', '.join(f'{n} {w}' for w, n in left_out.items()) if left_out else '')
main()
