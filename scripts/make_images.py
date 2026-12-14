# Social images for research-24 (headline: the rebinding) from claim-ledger numbers (R24-C03, C04, C08, C12), with their by-construction labels.
# Usage: uv run --with pillow python scripts/make_images.py assets   (macOS system fonts)
import sys
from PIL import Image, ImageDraw, ImageFont
F = "/System/Library/Fonts/"
def font(path, size, index=0): return ImageFont.truetype(F + path, size, index=index)
PAPER, INK, MUTED, RUST, RULE = "#F3EFE6", "#16191D", "#4A5058", "#A63F17", "#CFC7B8"

def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
for c in (INK, MUTED, RUST): assert contrast(c, PAPER) >= 4.5, c

def render(w, h, out):
    im = Image.new("RGB", (w, h), PAPER); d = ImageDraw.Draw(im)
    L, R = 64, w - 64
    boxes = []
    def text(xy, s, f, fill, maxw):
        x0, y0, x1, y1 = d.textbbox(xy, s, font=f)
        assert x1 - x0 <= maxw, (s, x1 - x0, maxw)
        for b in boxes:
            assert x1 <= b[0] or x0 >= b[2] or y1 <= b[1] or y0 >= b[3], ("collision", s)
        boxes.append((x0, y0, x1, y1)); d.text(xy, s, font=f, fill=fill)
        return y1
    serif_b, serif = font("Supplemental/Charter.ttc", 50, 2), font("Supplemental/Charter.ttc", 24, 0)
    din = font("Supplemental/DIN Alternate Bold.ttf", 60)
    small = font("Avenir Next.ttc", 20, 5); demi = font("Avenir Next.ttc", 20, 2); mono = font("Menlo.ttc", 19)
    colw = 680
    y = text((L, 44), "A killed call's id can point to another session", font("Supplemental/Charter.ttc", 48, 3), INK, R - L)
    y = text((L, y + 14), "agentgateway v1.8.1 at global debug, after a crash and restart; Docker MCP Gateway and ContextForge compared",
             font("Supplemental/Charter.ttc", 21, 0), MUTED, R - L)
    top = y + 30
    y = top - 26
    y = text((L, y + 26), "At info,request=debug: no wrong binding in 30 of 30 draws.", demi, INK, colw)
    y = text((L, y + 4), "By construction: no line at that level carries the killed call's id", font("Avenir Next.ttc", 17, 2), MUTED, colw)
    d.line((L, y + 20, L + colw, y + 20), fill=RULE, width=2)
    # third item: the label a reader needs next to the headline number (None when the count is measured)
    stats = [("30 / 30", "draws where the wrong bindings matched", "the draw-only prediction, at global debug",
              "Deterministic: confirms the code path, not a rate"),
             ("69 / 69", "in-flight calls with no access line,", "at global debug, SIGKILL", None),
             ("0 / 40", "wrong bindings left with session-plus-id", "or restart-line joins, at global debug",
              "By construction: neither join crosses a session or restart")]
    sy = y + 30
    din = font("Supplemental/DIN Alternate Bold.ttf", 46)
    body = font("Avenir Next.ttc", 19, 5)
    label = font("Avenir Next.ttc", 17, 2)
    for n, a, b, lab in stats:
        text((L, sy), n, din, RUST, 170)
        ay = text((L + 190, sy + 2), a, body, INK, colw - 190)
        by = text((L + 190, ay + 4), b, body, INK, colw - 190)
        if lab: by = text((L + 190, by + 6), lab, label, MUTED, colw - 190)
        sy = by + 22
    assert sy <= h - 90, sy
    # identity motif: the same id on both sides of the restart line
    px = L + colw + 48; pw = R - px
    rows = [("", '"request.id":7', "session A, killed in flight", INK),
            ("", "version: 1.8.1", "restart line, counter at 1", MUTED),
            ("", '"request.id":7', "session B, after the restart", INK),
            ("", "id-only lookup", "one access line, wrong session", RUST)]
    ry = top + 22
    for tag, a, b, col in rows:
        ry = text((px + 22, ry), a, mono, col, pw - 44)
        if b: ry = text((px + 22, ry + 4), b, small, MUTED if col != RUST else RUST, pw - 44)
        ry += 18
    d.rectangle((px, top, R, ry + 4), outline=RULE, width=2)
    assert ry + 4 <= h - 96, ry
    d.line((L, h - 78, R, h - 78), fill=RULE, width=2)
    text((L, h - 60), "Efi Jeremiah  |  github.com/efij", demi, INK, 600)
    text((R - d.textlength("190 draws, 18 cells, synthetic calls, no egress.", font=small), h - 60),
         "190 draws, 18 cells, synthetic calls, no egress.", small, MUTED, 600)
    im.save(out, optimize=True)

out = sys.argv[1]
render(1200, 630, out + "/og-image.png")
render(1200, 627, out + "/linkedin-image.png")
print("ok")
