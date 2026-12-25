"""Parametric two-part enclosure for an ESP32-S3 dev board (ESP32-S3-DevKitC-1 class).

Run inside FreeCAD (GUI) via the freecad-mcp server:

    exec(compile(open('/home/he/ai/hw-lab/mechanical/esp32-case/build_case.py').read(),
                 'build_case.py', 'exec'))

All dimensions in millimetres.  Origin: board centre in XY, Z = 0 at the bottom of
the base.  +X is the USB-C end, -X is the antenna end.  Change the values in
PARAMS and re-run to regenerate the whole model (it rebuilds the document).

Model layout
------------
Base : floor + 4 walls, USB-C slot in the +X wall, a centre rail and 4 corner
       pads that carry the PCB (leaving room underneath for a 2.54 mm header).
Lid  : 2.4 mm plate with an inner press-fit tongue (0.15 mm clearance per side),
       a control window over the BOOT/RESET/RGB-LED area, an antenna window over
       the WROOM antenna and three vent slots over the module.
"""

import FreeCAD as App
import Part

PARAMS = {
    # --- board (ESP32-S3-DevKitC-1: 63.0 x 25.5 mm PCB, dual USB-C on +X) ----
    "board_L": 63.0,      # along X
    "board_W": 25.5,      # along Y
    "board_t": 1.6,       # PCB thickness
    # --- shell -------------------------------------------------------------
    "clearance": 0.6,     # PCB edge to inner wall, per side (also absorbs connector overhang)
    "wall": 2.4,          # wall thickness
    "floor": 2.0,         # floor thickness
    "rail_h": 4.0,        # PCB seat height above floor top (room for 2.54 mm header below)
    "headroom": 5.6,      # free height above PCB top surface (module + USB-C receptacle)
    "lid_t": 2.4,         # lid plate thickness
    "tongue_t": 1.6,      # press-fit tongue wall thickness
    "tongue_h": 1.5,      # tongue height below lid inner face
    "tongue_clear": 0.15, # radial clearance of the tongue in the cavity
    # --- USB-C slot in the +X wall (covers both USB-C receptacles) ---------
    "usb_slot_w": 20.0,   # along Y
    "usb_slot_z0": 6.8,   # bottom of slot above Z=0
    "usb_slot_h": 4.4,    # slot height
    # --- lid openings ------------------------------------------------------
    "ctrl_x0": 10.0, "ctrl_x1": 24.0, "ctrl_y": 8.0,     # BOOT / RESET / RGB LED window
    "ant_x0": -30.0, "ant_x1": -20.0, "ant_y": 9.0,      # antenna window (module end)
    "vent_x0": -18.0, "vent_len": 12.0, "vent_w": 2.0,   # 3 vents over the module
    "vent_y": (-4.0, 0.0, 4.0),
}

DOC_NAME = "ESP32S3Case"


def build():
    p = PARAMS
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)

    L = p["board_L"] + 2 * p["clearance"]
    W = p["board_W"] + 2 * p["clearance"]
    inner_L, inner_W = L, W
    outer_L = inner_L + 2 * p["wall"]
    outer_W = inner_W + 2 * p["wall"]

    floor = p["floor"]
    seat_z = floor + p["rail_h"]                     # PCB bottom
    pcb_top = seat_z + p["board_t"]
    lid_inner_z = pcb_top + p["headroom"]            # = base wall top
    base_h = lid_inner_z
    total_h = lid_inner_z + p["lid_t"]

    hx, hy = outer_L / 2.0, outer_W / 2.0
    hix, hiy = inner_L / 2.0, inner_W / 2.0

    def box(name, size, pos, label=None):
        o = doc.addObject("Part::Box", name)
        o.Length, o.Width, o.Height = size
        o.Placement.Base = App.Vector(*pos)
        if label:
            o.Label = label
        return o

    # ------------------------------------------------------------------ base
    base_blank = box("Base_Blank", (outer_L, outer_W, base_h), (-hx, -hy, 0.0),
                     "Base_OuterBlank")
    base_cavity = box("Base_Cavity", (inner_L, inner_W, base_h - floor + 1.0),
                      (-hix, -hiy, floor), "Base_Cavity")
    base_shell = doc.addObject("Part::Cut", "Base_Shell")
    base_shell.Base, base_shell.Tool = base_blank, base_cavity
    base_shell.Label = "Base_Shell"

    # PCB carriers: one centre rail along X + 4 corner pads (clear of the headers)
    rail = box("Rail_Center", (inner_L, 4.0, p["rail_h"]), (-hix, -2.0, floor),
               "PCB_CenterRail")
    pad_L = 3.6
    pads = []
    for sx, sy, nm in ((1, 1, "Pad_XP_YP"), (1, -1, "Pad_XP_YN"),
                       (-1, 1, "Pad_XN_YP"), (-1, -1, "Pad_XN_YN")):
        x0 = hix - pad_L if sx > 0 else -hix
        y0 = 8.0 if sy > 0 else -12.0
        pads.append(box(nm, (pad_L, 4.0, p["rail_h"]), (x0, y0, floor), nm))

    base_add = doc.addObject("Part::MultiFuse", "Base_Add")
    base_add.Shapes = [base_shell, rail] + pads
    base_add.Label = "Base_Additive"

    usb_slot = box("Cut_USB_Slot",
                   (p["wall"] + 2.6, p["usb_slot_w"], p["usb_slot_h"]),
                   (hix - 1.0, -p["usb_slot_w"] / 2.0, p["usb_slot_z0"]),
                   "Cut_USB_Slot")
    base = doc.addObject("Part::Cut", "Base")
    base.Base, base.Tool = base_add, usb_slot
    base.Label = "Case_Base"

    # ------------------------------------------------------------------- lid
    lid_blank = box("Lid_Blank", (outer_L, outer_W, p["lid_t"]),
                    (-hx, -hy, lid_inner_z), "Lid_Plate")
    t_outer_L = inner_L - 2 * p["tongue_clear"]
    t_outer_W = inner_W - 2 * p["tongue_clear"]
    tongue_outer = box("Tongue_Outer",
                       (t_outer_L, t_outer_W, p["tongue_h"] + 0.5),
                       (-t_outer_L / 2.0, -t_outer_W / 2.0,
                        lid_inner_z - p["tongue_h"]), "Tongue_Outer")
    tongue_inner = box("Tongue_Inner",
                       (t_outer_L - 2 * p["tongue_t"], t_outer_W - 2 * p["tongue_t"],
                        p["tongue_h"] + 1.5),
                       (-(t_outer_L / 2.0 - p["tongue_t"]),
                        -(t_outer_W / 2.0 - p["tongue_t"]),
                        lid_inner_z - p["tongue_h"] - 0.5), "Tongue_Inner")
    tongue = doc.addObject("Part::Cut", "Tongue")
    tongue.Base, tongue.Tool = tongue_outer, tongue_inner
    tongue.Label = "Lid_Tongue"

    lid_raw = doc.addObject("Part::Fuse", "Lid_Raw")
    lid_raw.Base, lid_raw.Tool = lid_blank, tongue
    lid_raw.Label = "Lid_Raw"

    cutters = []
    cutters.append(box("Cut_Ctrl_Window",
                       (p["ctrl_x1"] - p["ctrl_x0"], 2 * p["ctrl_y"], p["lid_t"] + 3.0),
                       (p["ctrl_x0"], -p["ctrl_y"], lid_inner_z - 1.0),
                       "Cut_ControlWindow"))
    cutters.append(box("Cut_Ant_Window",
                       (p["ant_x1"] - p["ant_x0"], 2 * p["ant_y"], p["lid_t"] + 3.0),
                       (p["ant_x0"], -p["ant_y"], lid_inner_z - 1.0),
                       "Cut_AntennaWindow"))
    for i, vy in enumerate(p["vent_y"], start=1):
        cutters.append(box("Cut_Vent_%d" % i,
                           (p["vent_len"], p["vent_w"], p["lid_t"] + 3.0),
                           (p["vent_x0"], vy - p["vent_w"] / 2.0, lid_inner_z - 1.0),
                           "Cut_Vent_%d" % i))
    lid_cutters = doc.addObject("Part::MultiFuse", "Lid_Cutters")
    lid_cutters.Shapes = cutters
    lid_cutters.Label = "Lid_Cutters"

    lid = doc.addObject("Part::Cut", "Lid")
    lid.Base, lid.Tool = lid_raw, lid_cutters
    lid.Label = "Case_Lid"

    doc.recompute()

    # tidy view: only the two finished solids visible
    for o in doc.Objects:
        o.Visibility = o.Name in ("Base", "Lid")
    try:
        base.ViewObject.ShapeColor = (0.25, 0.28, 0.32)
        lid.ViewObject.ShapeColor = (0.15, 0.45, 0.75)
    except Exception:
        pass
    App.ActiveDocument = doc
    doc.recompute()

    print("PARAMS:")
    for k, v in p.items():
        print("  %-14s %s" % (k, v))
    print("inner  %.2f x %.2f  outer %.2f x %.2f x %.2f mm" % (inner_L, inner_W, outer_L, outer_W, total_h))
    print("seat_z %.2f  pcb_top %.2f  lid_inner_z %.2f" % (seat_z, pcb_top, lid_inner_z))
    for o in (base, lid):
        bb = o.Shape.BoundBox
        print("%-10s vol %9.1f mm3  bbox X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] solids %d valid %s"
              % (o.Name, o.Shape.Volume, bb.XMin, bb.XMax, bb.YMin, bb.YMax,
                 bb.ZMin, bb.ZMax, len(o.Shape.Solids), o.Shape.isValid()))
    return doc


build()
