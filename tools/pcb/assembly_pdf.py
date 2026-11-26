"""Assembly drawing (disegno di montaggio) from F.Fab, as a PDF.

Adapted from tools/pcb/assembly_pdf.py of ARM-9pin-19pin-adapter (itself from Probe-ably).

F.Fab holds each part's body outline, pin-1 mark and reference; it is not
manufactured. This script copies the KiCad project to a temporary folder, and
there (never in the project) sizes and centres every F.Fab reference on its
part (text fitted to the courtyard, vertical on tall parts, 0.35-1.2 mm), adds
an F.Fab reference to the parts that have none, moves the
F.Fab body outline of two-pad parts off F.Fab, because it would run through
the text, removes tracks, vias and zones, hides the values, and uses the PCB title block (title, revision,
company) with the date of the PCB file. It then plots two SVGs on the
same A4 page at SCALE: the pads (F.Cu) recoloured light grey, and Edge.Cuts +
F.Fab in black with the title block; they are stacked and converted to PDF with
rsvg-convert. Nothing in the project changes except the output PDF.

KiCad may stay open: only the saved files are read.

Usage: python3 tools/pcb/assembly_pdf.py FlexiSwitch-USB/FlexiSwitch-USB.kicad_pcb FlexiSwitch-USB/FlexiSwitch-USB-assembly.pdf
"""
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile

import pcbnew

SCALE = 2.2        # 49 x 80 mm board -> 108 x 176 mm on A4 landscape
SHIFT_X = -54      # mm on the page: board centred left of the title block, which it would overlap
SHEET_LAYER = "User.1"   # empty layer, plotted only for the drawing sheet
ALTERNATIVES = ("J4", "J6")   # footprints on top of each other: one reference "J4/J6"
MIN_T, MAX_T = 0.35, 1.2   # mm, reference text height
GREY = "#C0C0C0"
NOTES = (
    "References from F.Fab; values in the BOM. JLCPCB fits the parts of production/bom.csv.",
    "By hand: C3, SW1, SW2, SW3, U7. Not fitted: Y1, C10, C11 (no crystal), J5 (UART).",
    "J4/J6: alternative SWD footprints in the same place, not fitted; fit one if needed.",
)


def fab_reference(fp):
    """The F.Fab reference text of the footprint; one is added when it has none."""
    if fp.Reference().GetLayer() == pcbnew.F_Fab:   # e.g. mounting holes: the field itself
        return fp.Reference()
    for t in fp.GraphicalItems():
        if t.GetClass() == "PCB_TEXT" and t.GetLayer() == pcbnew.F_Fab and "REFERENCE" in t.GetText():
            return t
    t = pcbnew.PCB_TEXT(fp)
    t.SetText("${REFERENCE}")
    t.SetLayer(pcbnew.F_Fab)
    fp.Add(t)
    return t


def fit_refs(path, date):
    board = pcbnew.LoadBoard(path)
    mm, F = pcbnew.ToMM, pcbnew.FromMM
    tb = board.GetTitleBlock()
    tb.SetTitle(tb.GetTitle() + ": assembly drawing, top side")
    tb.SetDate(date)
    for i, note in enumerate(reversed(NOTES)):   # KiCad prints comment 0 at the bottom
        tb.SetComment(i, note)
    for item in list(board.GetTracks()) + list(board.Zones()):   # pads only: no tracks, vias, pours
        board.Delete(item)
    for fp in board.GetFootprints():
        fp.Value().SetVisible(False)
        fp.BuildCourtyardCaches()
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        if not cy.OutlineCount() or not len(fp.Pads()):
            continue
        bb = cy.BBox()
        w, h = mm(bb.GetWidth()), mm(bb.GetHeight())
        if len(fp.Pads()) == 2:
            for g in fp.GraphicalItems():
                if g.GetLayer() == pcbnew.F_Fab and g.GetClass() != "PCB_TEXT":
                    g.SetLayer(pcbnew.User_9)
        n = len(fp.GetReference())
        size = max(MIN_T, min(MAX_T, max(w, h) * 0.8 / (n * 0.9), min(w, h) * 0.75))
        t = fab_reference(fp)
        t.SetVisible(True)
        t.SetTextSize(pcbnew.VECTOR2I(F(size), F(size)))
        t.SetTextThickness(F(max(0.06, size * 0.12)))
        t.SetKeepUpright(True)
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        t.SetTextAngleDegrees(90 if h > w * 1.3 else 0)
        t.SetPosition(pcbnew.VECTOR2I(bb.Centre().x, bb.Centre().y))
    # one reference below the alternative footprints: inside, it would cross their outlines
    alt = [fp for fp in board.GetFootprints() if fp.GetReference() in ALTERNATIVES]
    if alt:
        boxes = [fp.GetCourtyard(pcbnew.F_CrtYd).BBox() for fp in alt]
        for fp in alt[1:]:
            fab_reference(fp).SetLayer(pcbnew.User_9)   # a hidden PCB_TEXT is plotted anyway
        t = fab_reference(alt[0])
        t.SetText("/".join(ALTERNATIVES))
        t.SetTextAngleDegrees(0)
        t.SetTextSize(pcbnew.VECTOR2I(F(1.0), F(1.0)))
        t.SetTextThickness(F(0.12))
        t.SetPosition(pcbnew.VECTOR2I(boxes[0].Centre().x, max(bb.GetBottom() for bb in boxes) + F(1.0)))
    pcbnew.SaveBoard(path, board)


def main(pcb, out):
    pcb, out = os.path.abspath(pcb), os.path.abspath(out)
    with tempfile.TemporaryDirectory() as tmp:
        proj = os.path.join(tmp, "proj")
        shutil.copytree(os.path.dirname(pcb), proj,
                        ignore=shutil.ignore_patterns("*-backups", "~*.lck", "*.pdf", "production", "3d_models"))
        copy = os.path.join(proj, os.path.basename(pcb))
        date = datetime.date.fromtimestamp(os.path.getmtime(pcb)).isoformat()
        fit_refs(copy, date)
        svg = lambda name, layers, sheet: subprocess.run(
            ["kicad-cli", "pcb", "export", "svg", "--mode-single", "--layers", layers,
             "--black-and-white", "--page-size-mode", "0", "--scale", str(SCALE)]
            + ([] if sheet else ["--exclude-drawing-sheet"])
            + ["-o", os.path.join(tmp, name), copy], check=True, capture_output=True)
        svg("sheet.svg", SHEET_LAYER, True)
        svg("pads.svg", "F.Cu", False)
        svg("fab.svg", "Edge.Cuts,F.Fab", False)
        read = lambda name: open(os.path.join(tmp, name), encoding="utf-8").read()
        body = lambda text: text[text.index(">", text.index("<svg")) + 1:text.rindex("</svg>")]
        sheet, pads, fab = read("sheet.svg"), read("pads.svg").replace("#000000", GREY), read("fab.svg")
        # same page size and scale, so the files share coordinates (mm); pads go underneath
        merged = (sheet[:sheet.index(">", sheet.index("<svg")) + 1] + body(sheet)
                  + f'<g transform="translate({SHIFT_X},0)">' + body(pads) + body(fab) + "</g></svg>")
        with open(os.path.join(tmp, "merged.svg"), "w", encoding="utf-8") as f:
            f.write(merged)
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", out, os.path.join(tmp, "merged.svg")],
                       check=True, capture_output=True)
    print(f"assembly drawing: {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
