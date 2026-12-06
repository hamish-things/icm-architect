#!/usr/bin/env python3
"""Render the chat-oriented canvas from ICM stage contracts."""
import argparse
import json
import re
from pathlib import Path

STAGE_BLOCK = re.compile(r"^\x60\x60\x60workflow-stage\s*\n(.*?)^\x60\x60\x60\s*$", re.M | re.S)
TEMPLATE = Path(__file__).resolve().parents[1] / "assets/workflow-canvas/canvas.html"


def render(catalog_path):
    catalog = json.loads(catalog_path.read_text())
    groups = []
    records = {}
    for relative_path in catalog["stages"]:
        path = catalog_path.parent / relative_path
        block = STAGE_BLOCK.search(path.read_text())
        if not block:
            raise ValueError(f"{path}: missing workflow-stage block")
        group = json.loads(block[1])
        stage_records = group.pop("records")
        if records.keys() & stage_records.keys():
            raise ValueError(f"{path}: duplicate decision ID")
        if set(group["nodes"]) != stage_records.keys() | {"in", "end"}:
            raise ValueError(f"{path}: decisions must match the stage nodes")
        records.update(stage_records)
        groups.append(group)
    by_key = {group["key"]: group for group in groups}
    if len(by_key) != len(groups) or any("." in key or not key for key in by_key):
        raise ValueError("Stage keys must be distinct, nonempty and contain no dots")
    for group in groups:
        for node in group["nodes"].values():
            for label, target in node["edges"]:
                key, decision = target.split(".", 1) if "." in target else (group["key"], target)
                if not label or key not in by_key or decision not in by_key[key]["nodes"]:
                    raise ValueError(f"{group['key']}: invalid route {label!r} to {target!r}")
    workflow = {
        "key": catalog["key"],
        "title": catalog["title"],
        "stages": list(by_key),
        **{k: catalog[k] for k in ("trace", "walk", "pauses", "omissions") if k in catalog},
    }
    data = {"title": catalog["title"], "status": catalog["status"],
            "groups": groups, "records": records, "workflows": [workflow]}
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    output = catalog_path.with_suffix(".html")
    output.write_text(TEMPLATE.read_text().replace("__WORKFLOW_DATA__", payload, 1))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    print(render(parser.parse_args().catalog))
