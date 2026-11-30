#!/usr/bin/env python3
"""
Convert master_part_list.csv to 4 segmented JSON manifests matching Vega Strike 0.10.x
and Assets-Production standards:
  - master_part_list.json: General commodities and trade goods
  - master_ship_list.json: Purchasable starships (categoryname: starships/...)
  - master_component_list.json: Ship upgrades and equipment (categoryname: upgrades/...)
  - master_asteroid_list.json: Asteroids and minable fragments (categoryname: Fragments/...)
"""

import csv
import json
import os
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO_DIR, "master_part_list.csv")

PARTS_JSON_PATH = os.path.join(REPO_DIR, "master_part_list.json")
SHIPS_JSON_PATH = os.path.join(REPO_DIR, "master_ship_list.json")
COMPONENTS_JSON_PATH = os.path.join(REPO_DIR, "master_component_list.json")
ASTEROIDS_JSON_PATH = os.path.join(REPO_DIR, "master_asteroid_list.json")

DEFAULT_KEYS = ("file", "categoryname", "price", "mass", "volume", "description")


def modify_item(item):
    cat = item.get("categoryname", "")
    f = item.get("file", "")
    if cat.startswith("Passengers"):
        item["passenger"] = True
    if f in ("Slaves", "Pilot"):
        item["passenger"] = True
        item["slave"] = True
    if cat.startswith("upgrades"):
        item["upgrade"] = True


def categorize_item(item):
    cat = item.get("categoryname", "")
    if cat.startswith("Fragments"):
        return "asteroid"
    elif cat.startswith("starships"):
        return "ship"
    elif cat.startswith("upgrades"):
        return "component"
    else:
        return "part"


def is_header_row(row):
    if not row:
        return False
    return row[0].strip().lower() == "file"


def convert_parts():
    if not os.path.exists(CSV_PATH):
        print(f"Error: {CSV_PATH} not found", file=sys.stderr)
        sys.exit(1)

    parts = []
    ships = []
    components = []
    asteroids = []

    with open(CSV_PATH, mode="r", newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        try:
            first_row = next(reader)
        except StopIteration:
            print(f"Error: {CSV_PATH} is empty", file=sys.stderr)
            sys.exit(1)

        if is_header_row(first_row):
            data_rows = reader
        else:
            print("Notice: Header row not detected in master parts CSV; using canonical keys.")
            data_rows = [first_row] + list(reader)

        for row in data_rows:
            if not row or not row[0].strip():
                continue
            item = {}
            for k, v in zip(DEFAULT_KEYS, row):
                item[k] = v.strip()
            modify_item(item)

            category = categorize_item(item)
            if category == "asteroid":
                asteroids.append(item)
            elif category == "ship":
                ships.append(item)
            elif category == "component":
                components.append(item)
            else:
                parts.append(item)

    outputs = [
        ("parts", parts, PARTS_JSON_PATH),
        ("ships", ships, SHIPS_JSON_PATH),
        ("components", components, COMPONENTS_JSON_PATH),
        ("asteroids", asteroids, ASTEROIDS_JSON_PATH),
    ]

    for name, data, path in outputs:
        with open(path, "w", encoding="utf-8") as json_file:
            json.dump(data, json_file, indent=4)

    total = len(parts) + len(ships) + len(components) + len(asteroids)
    print(f"Successfully converted {total} items from {CSV_PATH}:")
    print(f"  - {len(parts)} trade goods -> {PARTS_JSON_PATH}")
    print(f"  - {len(ships)} starships -> {SHIPS_JSON_PATH}")
    print(f"  - {len(components)} components/upgrades -> {COMPONENTS_JSON_PATH}")
    print(f"  - {len(asteroids)} asteroids/fragments -> {ASTEROIDS_JSON_PATH}")


if __name__ == "__main__":
    convert_parts()
