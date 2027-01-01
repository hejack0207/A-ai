"""Review renders for the wind-up frog toy — run inside the FreeCAD GUI.

    import xmlrpc.client
    s = xmlrpc.client.ServerProxy("http://127.0.0.1:9875")
    s.execute_code("exec(open('/home/he/ai/hw-lab/merchanical/merch-frog/preview_views.py').read())\\nrender_all()")

Produces docs/preview_*.png. Does not modify the model file.
"""
import os
import time
import FreeCAD as App
import FreeCADGui as Gui

BASE = "/home/he/ai/hw-lab/merchanical/merch-frog"
FCSTD = os.path.join(BASE, "merch_frog.FCStd")
DOCS = os.path.join(BASE, "docs")

COLORS = {
    "Body_Lower":       (0.16, 0.50, 0.26),
    "Body_Upper":       (0.20, 0.58, 0.30),
    "HindLeg_L":        (0.14, 0.44, 0.23),
    "HindLeg_R":        (0.14, 0.44, 0.23),
    "FrontFoot_L":      (0.14, 0.44, 0.23),
    "FrontFoot_R":      (0.14, 0.44, 0.23),
    "Wind_Key":         (0.86, 0.68, 0.24),
    "GreatWheel":       (0.62, 0.66, 0.72),
    "Gear_G2":          (0.62, 0.66, 0.72),
    "Gear_G3":          (0.62, 0.66, 0.72),
    "Pinion_A":         (0.82, 0.64, 0.26),
    "Pinion_B":         (0.82, 0.64, 0.26),
    "Barrel":           (0.70, 0.56, 0.28),
    "Mainspring":       (0.26, 0.27, 0.31),
    "Arbor_A1":         (0.74, 0.76, 0.80),
    "Arbor_A2":         (0.74, 0.76, 0.80),
    "Arbor_A3":         (0.74, 0.76, 0.80),
    "Crank_Pin":        (0.74, 0.76, 0.80),
    "Hip_Shaft":        (0.74, 0.76, 0.80),
    "Movement_Plate":   (0.80, 0.80, 0.82),
    "Connecting_Rod":   (0.88, 0.42, 0.14),
    "Kick_Lever":       (0.90, 0.62, 0.18),
}

SHELL = ["Body_Lower", "Body_Upper"]
EXTERNAL = ["HindLeg_L", "HindLeg_R", "FrontFoot_L", "FrontFoot_R", "Wind_Key", "Hip_Shaft"]
MOVEMENT = ["Barrel", "Mainspring", "GreatWheel", "Pinion_A", "Gear_G2", "Pinion_B",
            "Gear_G3", "Crank_Pin", "Arbor_A1", "Arbor_A2", "Arbor_A3",
            "Movement_Plate", "Connecting_Rod", "Kick_Lever"]


def _doc():
    for name in list(App.listDocuments()):
        App.closeDocument(name)
    doc = App.openDocument(FCSTD)
    Gui.activeDocument().activeView().viewAxonometric()
    for obj in doc.Objects:
        vo = obj.ViewObject
        if vo is None or not hasattr(vo, "ShapeColor"):
            if vo is not None:
                vo.Visibility = False          # document groups
            continue
        vo.ShapeColor = COLORS.get(obj.Name, (0.7, 0.7, 0.7))
        obj.ViewObject.LineColor = (0.05, 0.05, 0.05)
        obj.ViewObject.LineWidth = 1.0
        obj.ViewObject.DisplayMode = "Flat Lines"
        obj.ViewObject.Visibility = True
    return doc


def _show(doc, names):
    for obj in doc.Objects:
        vo = obj.ViewObject
        if vo is None or not hasattr(vo, "ShapeColor"):
            continue
        vo.Visibility = obj.Name in names


def _shift(doc, name, vec):
    obj = doc.getObject(name)
    obj.Placement.Base = obj.Placement.Base + App.Vector(*vec)


def _shot(doc, filename, view="axo", width=1700, height=1050):
    gui = Gui.activeDocument()
    view_funcs = {
        "axo": gui.activeView().viewAxonometric,
        "front": gui.activeView().viewFront,
        "rear": gui.activeView().viewRear,
        "top": gui.activeView().viewTop,
        "left": gui.activeView().viewLeft,
        "right": gui.activeView().viewRight,
    }
    if view == "hero":
        # front-right-top three-quarter view (key side, head towards camera)
        gui.activeView().viewFront()
        rot = App.Rotation(App.Vector(0, 0, 1), 145.0).multiply(
            App.Rotation(App.Vector(1, 0, 0), 22.0))
        gui.activeView().setCameraOrientation(rot.Q)
    else:
        view_funcs[view]()
    Gui.runCommand("Std_ViewFitAll")
    Gui.updateGui()
    time.sleep(0.4)
    path = os.path.join(DOCS, filename)
    gui.activeView().saveImage(path, width, height, "White")
    return path


def render_all():
    out = []
    os.makedirs(DOCS, exist_ok=True)

    # 1 — closed toy, three-quarter front view
    doc = _doc()
    _show(doc, SHELL + EXTERNAL)
    out.append(_shot(doc, "preview_assembled.png", "hero"))

    # 2 — side elevation (gear plane is XZ, so this is the "mechanism" side)
    doc = _doc()
    _show(doc, SHELL + EXTERNAL)
    out.append(_shot(doc, "preview_side.png", "rear"))

    # 3 — cutaway: lower shell + full movement, lid removed
    doc = _doc()
    _show(doc, ["Body_Lower"] + EXTERNAL + MOVEMENT)
    out.append(_shot(doc, "preview_cutaway.png", "hero"))
    # 3b - cutaway from above, to show the gear train in the shell
    out.append(_shot(doc, "preview_top.png", "top"))

    # 4 — movement only, viewed onto the gear train (+Y side)
    doc = _doc()
    _show(doc, MOVEMENT + ["Wind_Key"])
    out.append(_shot(doc, "preview_mechanism.png", "hero"))

    # 5 — exploded: lid up, movement pulled out, legs and key detached
    doc = _doc()
    _show(doc, SHELL + EXTERNAL + MOVEMENT)
    _shift(doc, "Body_Upper", (0, 0, 95))
    for n in MOVEMENT:
        _shift(doc, n, (0, -105, 12))
    _shift(doc, "Wind_Key", (0, 45, 0))
    _shift(doc, "HindLeg_R", (0, 30, 0))
    _shift(doc, "HindLeg_L", (0, -30, 0))
    _shift(doc, "FrontFoot_R", (28, 16, 0))
    _shift(doc, "FrontFoot_L", (28, -16, 0))
    out.append(_shot(doc, "preview_exploded.png", "hero"))

    # leave the assembled model on screen
    doc = _doc()
    _show(doc, SHELL + EXTERNAL)
    Gui.activeDocument().activeView().viewAxonometric()
    Gui.runCommand("Std_ViewFitAll")
    return "\n".join(out)
