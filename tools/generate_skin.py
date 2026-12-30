#!/usr/bin/env python3
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "plugins" / "Shaper" / "skins"


class Obj(list):
    pass


def obj(*pairs):
    return Obj(pairs)


def dump_json(value, level=0):
    pad = " " * level
    inner = " " * (level + 2)
    if isinstance(value, Obj):
        if not value:
            return "{}"
        parts = [inner + json.dumps(str(key), ensure_ascii=False) + ": " + dump_json(item, level + 2) for key, item in value]
        return "{\n" + ",\n".join(parts) + "\n" + pad + "}"
    if isinstance(value, dict):
        return dump_json(Obj(value.items()), level)
    if isinstance(value, (list, tuple)):
        if not value:
            return "[]"
        parts = [inner + dump_json(item, level + 2) for item in value]
        return "[\n" + ",\n".join(parts) + "\n" + pad + "]"
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    return json.dumps(value, ensure_ascii=False)


def bounds(x, y, w, h, focus="Yes", invalid="Hide"):
    return {
        "version": 1,
        "acceptsHWFocus": focus,
        "showWhenDataModelInvalid": invalid,
        "whenVisible": "Always",
        "boundsType": "Absolute",
        "bounds": f"{x} {y} {w} {h}",
    }


def entry(name, kind, data, parameter, box):
    remap = [] if parameter is None else [{"key": "Data", "value": f"Parameter {parameter}"}]
    return {
        "version": 2,
        "componentData": {"version": 1, "name": name, "type": kind, "data": data},
        "handle remapping": {"version": 1, "map": remap},
        "bounds": box,
    }


def action(on_action, handler, handle="Data", additional=""):
    return {
        "version": 1,
        "onAction": on_action,
        "handler": handler,
        "handleName": handle,
        "additionalData": additional,
    }


def slider(name, parameter, box):
    return entry(name, "Slider", {"version": 1, "handleName": "Data"}, parameter, box)


def text_style(size, colour="ffffffff", justification="left verticallyCentred"):
    return {
        "version": 1,
        "font": {"version": 1, "name": "Titillium Web", "style": "Regular", "height": float(size)},
        "colour": colour,
        "justification": justification,
        "case": "Original",
    }


def label(name, parameter, kind, box, size=24, justification="left verticallyCentred", text=None):
    data = {
        "version": 1,
        "textStyle": text_style(size, justification=justification),
        "type": kind,
        "handleName": "Data",
    }
    if text is not None:
        data["text"] = text
    return entry(name, "Label", data, parameter, box)


def fader(name, parameter, box, direction):
    data = {
        "version": 2,
        "sliderType": "ColourBar",
        "direction": direction,
        "backgroundColour": "ff2a2a2a",
        "outlineColour": "ff6a6a6c",
        "valueColour": "ffd31145",
        "isBipolar": False,
        "handleName": "Data",
    }
    return entry(name, "Slider", data, parameter, box)


def button(name, parameter, button_id, group_size, box, on_image="seg3_on.png", off_image="seg3_off.png"):
    data = {
        "version": 2,
        "onImage": on_image,
        "offImage": off_image,
        "buttonId": button_id,
        "numButtonsInGroup": group_size,
        "handleName": "Data",
        "gestureBehaviour": "Instant",
    }
    return entry(name, "Button", data, parameter, box)


def knob(name, parameter, box):
    data = {
        "version": 5,
        "knobType": "GenericNoLabel",
        "polarity": "UniPolar",
        "dragOrientation": "Vertical",
        "handleName": "Data",
    }
    return entry(name, "Knob", data, parameter, box)


def envelope():
    data = {
        "version": 1,
        "envelopeType": "Pitch",
        "envelopeStyle": "WithHeader",
        "envelopeName": "SHAPER",
        "backgroundColour": "00000000",
        "scaleColour": "ff3a3a3a",
        "lineColour": "ffd31145",
        "fillColour": "00000000",
        "highlightColour": "00000000",
        "lineWidth": 3,
        "handleWidth": 48,
        "handleHeight": 48,
        "handleShape": "Circle",
        "handleLineWidth": 2,
        "handleLineColour": "ffffffff",
        "handleFillColour": "ff1e1d1e",
        "handleTextColour": "00000000",
        "handleLineWidthOnPressed": 3,
        "handleLineColourOnPressed": "ffffffff",
        "handleFillColourOnPressed": "ffd31145",
        "handleTextColourOnPressed": "00000000",
        "handleArrowLineColourOnPressed": "ffffffff",
        "handleArrowFillColourOnPressed": "ffd31145",
        "pitchEnvelopeLevel1Handle": "Parameter 3",
        "pitchEnvelopeDelayHandle": "Invert/Parameter 4",
        "pitchEnvelopeLevel2Handle": "Parameter 5",
        "pitchEnvelopeAttackHandle": "Invert/Parameter 6",
        "pitchEnvelopeLevel3Handle": "Parameter 7",
        "pitchEnvelopeDecayHandle": "Invert/Parameter 8",
        "pitchEnvelopeSustainHandle": "Parameter 9",
        "pitchEnvelopeReleaseHandle": "Invert/Parameter 10",
        "pitchEnvelopeLevel5Handle": "Parameter 11",
        "forceHideShapeHandles": True,
        "forceCurveShape": 0.5,
        "curveType": "Quadratic",
    }
    return {
        "version": 2,
        "componentData": {"version": 1, "name": "envelope", "type": "Envelope", "data": data},
        "handle remapping": {"version": 1, "map": []},
        "bounds": bounds(23, 23, 790, 500, focus="Yes", invalid="Show"),
    }


def root(components, actions=None, ignore=False, colour="ff1e1d1e"):
    background = {"version": 1, "colour": colour, "image": ""}
    return {
        "version": 2,
        "actions": actions or [],
        "backgroundData": {"version": 1, "focussed": background, "unfocussed": background},
        "ignoreMousePresses": ignore,
        "disableCoarseDataWheel": False,
        "componentsData": components,
    }


def tab(name, index, components):
    return {
        "version": 1,
        "tabName": name,
        "fnKeyIndex": index,
        "fnKeySubIndex": 0,
        "componentDefinition": root(components),
        "qlinkBoundsData": [],
    }


def mode_controls():
    components = [label("mode name", 0, "Name", bounds(840, 23, 400, 30, focus="No"))]
    for index, (name, x) in enumerate([("LOOP", 840), ("1-SHOT", 950), ("MANUAL", 1060)]):
        box = bounds(x, 60, 77, 56)
        components.append(button(f"mode {name}", 0, index, 3, box))
        components.append(label(f"mode {name} caption", 0, "Text", box, size=22, justification="horizontallyCentred verticallyCentred", text=name))
        components.append(button(f"mode {name} hit", 0, index, 3, box, on_image="hit_area.png", off_image="hit_area.png"))
    return components


def cc_control():
    children = [slider("cc", None, bounds(15, 15, 370, 77))]
    actions = [
        action("Mouse Down", "Q-Link", "Data", ""),
        action("Double Click", "Show Overlay", "Data", "cc numeric overlay"),
        action("Enter Pressed", "Show Overlay", "Data", "cc numeric overlay"),
    ]
    return root(children, actions=actions, colour="00000000")


def cc_numeric_overlay():
    data = obj(
        ("version", 2),
        ("version", 1),
        ("actions", [action("Focus Lost", "Focus Lost", "Focus Lost", "")]),
        ("handleName", "Data"),
    )
    child = entry("overlay", "NumericOverlay", data, None, bounds(0, 0, 1280, 800, invalid="Show"))
    return root([child], ignore=True, colour="00000000")


def qlinks(values):
    return {f"Q-Link {index}": values.get(index, -1) for index in range(1, 17)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    kit = ROOT / "sdk" / "ui-kit" / "mpc-red"
    for name in ("seg3_on.png", "seg3_off.png", "hit_area.png"):
        shutil.copyfile(kit / name, OUT / name)

    main_components = [envelope()]
    main_components.extend(mode_controls())
    main_components.extend([
        entry("cc", "cc control", {"version": 1, "handleName": "Data"}, 1, bounds(840, 150, 400, 107)),
        slider("manual", 2, bounds(840, 277, 400, 107)),
        knob("timescale", 13, bounds(850, 404, 90, 90)),
        label("timescale name", 13, "Name", bounds(960, 414, 250, 30, focus="No")),
        label("timescale value", 13, "Value", bounds(960, 450, 250, 40, focus="No"), size=28, justification="right verticallyCentred"),
    ])
    main_tab = tab("SHAPER", 0, main_components)

    fader_components = []
    for index, parameter in enumerate([3, 5, 7, 9, 11]):
        x = 40 + index * 240
        fader_components.extend([
            label(f"p{parameter} name", parameter, "Name", bounds(x, 20, 200, 30, focus="No")),
            label(f"p{parameter} value", parameter, "Value", bounds(x, 50, 200, 30, focus="No"), size=26, justification="right verticallyCentred"),
            fader(f"p{parameter}", parameter, bounds(x + 20, 90, 160, 220), "Vertical"),
        ])

    for index, parameter in enumerate([4, 6, 8, 10]):
        y = 330 + index * 70
        fader_components.extend([
            label(f"t{parameter} name", parameter, "Name", bounds(40, y, 250, 30, focus="No")),
            label(f"t{parameter} value", parameter, "Value", bounds(300, y, 200, 30, focus="No"), size=26, justification="right verticallyCentred"),
            fader(f"t{parameter}", parameter, bounds(40, y + 35, 1160, 48), "Horizontal"),
        ])

    faders_tab = tab("FADERS", 1, fader_components)
    divisions = ["1/1", "1/2", "1/4", "1/8", "1/16", "1/32", "1/64"]
    tui = {
        "pageData": {
            "version": 1,
            "componentDefinitions": {
                "version": 2,
                "importFiles": [],
                "localComponentDefinitions": [
                    {"key": "cc control", "value": cc_control()},
                    {"key": "cc numeric overlay", "value": cc_numeric_overlay()},
                ],
            },
            "replacementStrings": [
                {"key": "Parameter 0", "value": ["Loop", "1-Shot", "Manual"]},
                {"key": "Parameter 13", "value": divisions},
            ],
            "info": {"version": 1, "type": "CompleteDescription"},
            "tabs": [main_tab, faders_tab],
        }
    }
    qlinks_data = {
        "version": 4,
        "info": {"version": 1, "type": "CompleteDescription"},
        "Screen Mode Q-Links": {
            "version": 4,
            "map": [
                {"Tab": 1, "SubTab": 1, "Bank Direction": "Column", "Q-Links": qlinks({1: 0, 2: 1, 3: 2, 4: 13})},
                {"Tab": 2, "SubTab": 1, "Bank Direction": "Column", "Q-Links": qlinks({1: 3, 2: 5, 3: 7, 4: 9, 5: 11, 6: 4, 7: 6, 8: 8, 9: 10})},
            ],
        },
        "Program Mode Q-Links": qlinks({index: index - 1 for index in range(1, 15)}),
    }
    (OUT / "TUI.json").write_text(dump_json(tui) + "\n", encoding="utf-8")
    (OUT / "Q-Links.json").write_text(dump_json(qlinks_data) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
