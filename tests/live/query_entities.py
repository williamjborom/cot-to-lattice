"""
William J Borom
"Wild Boar"
11DEC2026

"""

import json
import subprocess
import argparse

from pathlib import Path
from urllib.parse import quote

import cot_to_lattice as ctl

from publish_cot import load_config


BASE_DIR = Path(__file__).resolve().parent

JSON_FILE = BASE_DIR / "queried_entity.json"
COT_FILE = BASE_DIR / "queried_entity.xml"


def query_entity(config, entity_id):
    """Query a Lattice entity and return a dictionary."""

    endpoint = config["LATTICE_ENDPOINT"]
    environment_token = config["ENVIRONMENT_TOKEN"]
    sandbox_token = config["SANDBOXES_TOKEN"]

    entity_id = quote(entity_id, safe="")

    command = [
        "curl",
        "--silent",
        "--show-error",
        "--fail-with-body",
        "--connect-timeout", "10",
        "--max-time", "30",
        "--request", "GET",
        f"https://{endpoint}/api/v1/entities/{entity_id}",
        "--header",
        f"Authorization: Bearer {environment_token}",
        "--header",
        f"Anduril-Sandbox-Authorization: Bearer {sandbox_token}"
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:

        print(result.stdout)
        print(result.stderr)

        raise RuntimeError("Lattice entity query failed")

    return json.loads(result.stdout)


def main():

    parser = argparse.ArgumentParser(
        description="Query a Lattice entity and convert it to CoT"
    )

    parser.add_argument("entity_id")

    args = parser.parse_args()

    config = load_config()

    print("Querying Lattice entity...")

    entity = query_entity(config, args.entity_id)

    lattice_json = json.dumps(entity, indent=4)

    JSON_FILE.write_text(lattice_json)

    print("\n--- Native Lattice JSON ---\n")

    print(lattice_json)

    print("\n--- Transforming Lattice to CoT ---\n")

    cot_event = ctl.transform.lattice_to_cot(entity)

    COT_FILE.write_text(cot_event)

    print(cot_event)


if __name__ == "__main__":

    main()