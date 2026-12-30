#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "plugins" / "Shaper" / "skins"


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
    return {
        "version": 2,
        "componentData": {"version": 1, "name": name, "type": kind, "data": data},
        "handle remapping": {"version": 1, "map": [{"key": "Data", "value": f"Parameter {parameter}"}]},
        "bounds": box,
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


def label(name, parameter, kind, box, size=24, justification="left verticallyCentred"):
    data = {
        "version": 1,
        "textStyle": text_style(size, justification=justification),
        "type": kind,
        "handleName": "Data",
    }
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


def knob(name, parameter, box):
    data = {
        "version": 5,
        "knobType": "GenericLegacy",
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


def root(components):
    background = {"version": 1, "colour": "ff1e1d1e", "image": ""}
    return {
        "version": 2,
        "actions": [],
        "backgroundData": {"version": 1, "focussed": background, "unfocussed": background},
        "ignoreMousePresses": False,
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


def qlinks(values):
    return {f"Q-Link {index}": values.get(index, -1) for index in range(1, 17)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    main_tab = tab(
        "SHAPER",
        0,
        [
            envelope(),
            slider("mode", 0, bounds(840, 23, 400, 107)),
            slider("cc", 1, bounds(840, 150, 400, 107)),
            slider("manual", 2, bounds(840, 277, 400, 107)),
            knob("timescale", 13, bounds(850, 404, 90, 90)),
            label("timescale name", 13, "Name", bounds(960, 414, 250, 30, focus="No")),
            label("timescale value", 13, "Value", bounds(960, 450, 250, 40, focus="No"), size=28, justification="right verticallyCentred"),
        ],
    )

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

    tui = {
        "pageData": {
            "version": 1,
            "componentDefinitions": {"version": 2, "importFiles": [], "localComponentDefinitions": []},
            "replacementStrings": [
                {"key": "Parameter 0", "value": ["Loop", "1-Shot", "Manual"]},
                {"key": "Parameter 1", "value": [str(value) for value in range(128)]},
                {"key": "Parameter 13", "value": ["1/1", "1/2", "1/4", "1/8", "1/16", "1/32", "1/64"]},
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
    (OUT / "TUI.json").write_text(json.dumps(tui, indent=2) + "\n", encoding="utf-8")
    (OUT / "Q-Links.json").write_text(json.dumps(qlinks_data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
