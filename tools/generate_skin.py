#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "plugins" / "Shaper" / "skins"


def bounds(x, y, w, h, focus="Yes"):
    return {
        "version": 1,
        "acceptsHWFocus": focus,
        "showWhenDataModelInvalid": "Hide",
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


def envelope():
    data = {
        "version": 1,
        "envelopeType": "Pitch",
        "envelopeStyle": "WithHeader",
        "envelopeName": "SHAPER",
        "backgroundColour": "ff1e1d1e",
        "scaleColour": "ff3a3a3a",
        "lineColour": "ffd31145",
        "fillColour": "40d31145",
        "highlightColour": "ffffffff",
        "lineWidth": 3,
        "handleWidth": 15,
        "handleHeight": 10,
        "handleShape": "Circle",
        "handleLineWidth": 2,
        "handleLineColour": "ffffffff",
        "handleFillColour": "ff1e1d1e",
        "handleTextColour": "ffffffff",
        "handleLineWidthOnPressed": 2,
        "handleLineColourOnPressed": "ffffffff",
        "handleFillColourOnPressed": "ffd31145",
        "handleTextColourOnPressed": "ffffffff",
        "handleArrowLineColourOnPressed": "ffffffff",
        "handleArrowFillColourOnPressed": "ffd31145",
        "pitchEnvelopeLevel1Handle": "Parameter 3",
        "pitchEnvelopeDelayHandle": "Parameter 4",
        "pitchEnvelopeLevel2Handle": "Parameter 5",
        "pitchEnvelopeAttackHandle": "Parameter 6",
        "pitchEnvelopeLevel3Handle": "Parameter 7",
        "pitchEnvelopeDecayHandle": "Parameter 8",
        "pitchEnvelopeSustainHandle": "Parameter 9",
        "pitchEnvelopeReleaseHandle": "Parameter 10",
        "pitchEnvelopeLevel5Handle": "Parameter 11",
        "attackShapeHandle": "Invalid",
        "decayShapeHandle": "Invalid",
        "releaseShapeHandle": "Invalid",
        "forceHideShapeHandles": True,
        "forceCurveShape": 0.5,
        "curveType": "Quadratic",
    }
    return {
        "version": 2,
        "componentData": {"version": 1, "name": "envelope", "type": "Envelope", "data": data},
        "handle remapping": {"version": 1, "map": []},
        "bounds": bounds(23, 23, 790, 500),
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
    result = {f"Q-Link {index}": values.get(index, -1) for index in range(1, 17)}
    return result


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
            slider("timescale", 12, bounds(840, 404, 400, 107)),
        ],
    )
    point_parameters = list(range(3, 12))
    point_components = []
    for index, parameter in enumerate(point_parameters):
        column = index % 3
        row = index // 3
        point_components.append(slider(f"p{parameter}", parameter, bounds(23 + column * 320, 45 + row * 151, 278, 107)))
    points_tab = tab("POINTS", 1, point_components)

    tui = {
        "pageData": {
            "version": 1,
            "componentDefinitions": {"version": 2, "importFiles": [], "localComponentDefinitions": []},
            "replacementStrings": [
                {"key": "Parameter 0", "value": ["Loop", "1-Shot", "Manual"]},
                {"key": "Parameter 1", "value": [str(value) for value in range(128)]},
            ],
            "info": {"version": 1, "type": "CompleteDescription"},
            "tabs": [main_tab, points_tab],
        }
    }
    qlinks_data = {
        "version": 4,
        "info": {"version": 1, "type": "CompleteDescription"},
        "Screen Mode Q-Links": {
            "version": 4,
            "map": [
                {"Tab": 1, "SubTab": 1, "Bank Direction": "Column", "Q-Links": qlinks({1: 0, 2: 1, 3: 2, 4: 12})},
                {"Tab": 2, "SubTab": 1, "Bank Direction": "Column", "Q-Links": qlinks({index + 1: parameter for index, parameter in enumerate(point_parameters)})},
            ],
        },
        "Program Mode Q-Links": qlinks({index: index - 1 for index in range(1, 14)}),
    }
    (OUT / "TUI.json").write_text(json.dumps(tui, indent=2) + "\n", encoding="utf-8")
    (OUT / "Q-Links.json").write_text(json.dumps(qlinks_data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
