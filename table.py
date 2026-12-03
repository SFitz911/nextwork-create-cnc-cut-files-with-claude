"""Parametric CNC-cut side table: flat parts nested on a 48 x 96 in plywood sheet, exported as SVG + DXF quote drafts.
Units: inches. Simplified silhouette (two slotted legs crossing at 90 degrees, plus a round top). Draft for a shop quote,
not a manufacturing file: kerf, tooling and final tolerances are left for the shop to confirm."""
import json
import math

SHEET = (48.0, 96.0)
T = 0.75            # nominal 3/4 in plywood
FIT = 0.01          # target slot clearance per side
H, LEG_W, TOP_D = 22.0, 16.0, 20.0


def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def leg(slot_from_top, clearance=FIT):
    w = T + 2 * clearance
    half = (H) / 2
    # outline with a centre slot from top (leg A) or from bottom (leg B)
    if slot_from_top:
        return [(0, 0), (LEG_W, 0), (LEG_W, H), (LEG_W / 2 + w / 2, H), (LEG_W / 2 + w / 2, H - half),
                (LEG_W / 2 - w / 2, H - half), (LEG_W / 2 - w / 2, H), (0, H)]
    return [(0, 0), (LEG_W / 2 - w / 2, 0), (LEG_W / 2 - w / 2, half), (LEG_W / 2 + w / 2, half),
            (LEG_W / 2 + w / 2, 0), (LEG_W, 0), (LEG_W, H), (0, H)]


def circle(cx, cy, r, n=72):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def parts():
    return [
        {"name": "leg_A (slot from top)", "qty": 1, "poly": leg(True), "at": (1, 1)},
        {"name": "leg_B (slot from bottom)", "qty": 1, "poly": leg(False), "at": (1 + LEG_W + 1, 1)},
        {"name": "top (round)", "qty": 1, "poly": circle(TOP_D / 2, TOP_D / 2, TOP_D / 2), "at": (1, H + 3)},
    ]


def coupon():
    """Secret mission: a test coupon with tight / target / loose slots for a fit check before cutting the table."""
    polys, x = [], 0
    for label, c in (("tight", 0.0), ("target", FIT), ("loose", 0.03)):
        w = T + 2 * c
        polys.append({"name": f"slot_{label}_{w:.3f}in", "poly": rect(x + 1.0 - w / 2, 0, w, 1.5), "cut": "pocket-through"})
        x += 2.0
    return {"outline": rect(0, 0, 6.0, 3.0), "slots": polys}


def placed(p):
    ox, oy = p["at"]
    return [(x + ox, y + oy) for x, y in p["poly"]]


def bounds(pts):
    xs, ys = zip(*pts)
    return min(xs), min(ys), max(xs), max(ys)


def fit_report():
    rep = []
    for p in parts():
        x0, y0, x1, y1 = bounds(placed(p))
        rep.append({"part": p["name"], "inside_sheet": x0 >= 0 and y0 >= 0 and x1 <= SHEET[0] and y1 <= SHEET[1],
                    "bbox_in": [round(x1 - x0, 2), round(y1 - y0, 2)]})
    return rep


def svg(path="table.svg"):
    s = 10  # px per inch in the viewBox; physical size set in inches
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET[0]}in" height="{SHEET[1]}in" viewBox="0 0 {SHEET[0]} {SHEET[1]}">',
           f'<rect x="0" y="0" width="{SHEET[0]}" height="{SHEET[1]}" fill="none" stroke="#999" stroke-width="0.05"/>']
    for p in parts():
        pts = " ".join(f"{x:.3f},{y:.3f}" for x, y in placed(p))
        out.append(f'<polygon points="{pts}" fill="none" stroke="red" stroke-width="0.02"><title>{p["name"]}</title></polygon>')
    out.append("</svg>")
    open(path, "w").write("\n".join(out))


def dxf(path="table.dxf", polys=None):
    polys = polys or [placed(p) for p in parts()]
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "1", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for pts in polys:
        L += ["0", "LWPOLYLINE", "8", "CUT", "90", str(len(pts)), "70", "1"]
        for x, y in pts:
            L += ["10", f"{x:.4f}", "20", f"{y:.4f}"]
    L += ["0", "ENDSEC", "0", "EOF"]
    open(path, "w").write("\n".join(L) + "\n")


def parts_list():
    return [{"part": p["name"], "qty": p["qty"], "material": f'{T} in plywood (nominal)'} for p in parts()]


if __name__ == "__main__":
    svg(); dxf()
    c = coupon(); dxf("fit-coupon.dxf", [c["outline"]] + [s["poly"] for s in c["slots"]])
    json.dump({"sheet_in": SHEET, "fit": fit_report(), "parts": parts_list(),
               "coupon": [s["name"] for s in c["slots"]]}, open("quote.json", "w"), indent=2)
    print(json.dumps(fit_report(), indent=2))
