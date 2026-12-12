"""
William J Borom
"Wild Boar"
11DEC2026

"""

import json
import subprocess
import xml.etree.ElementTree as ET

from pathlib import Path
from datetime import datetime, timedelta, timezone

import cot_to_lattice as ctl


BASE_DIR = Path(__file__).resolve().parent

ENV_FILE = BASE_DIR / ".env"
COT_FILE2 = BASE_DIR / "cot_event.xml"
COT_FILE = BASE_DIR / "cot_event2.xml"
JSON_FILE = BASE_DIR / "lattice_entity.json"


def load_config():
    """Load Lattice configuration from the local .env file."""

    config = {}

    for line in ENV_FILE.read_text().splitlines():

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        key, value = line.split("=", 1)

        config[key.strip()] = value.strip().strip('"').strip("'")

    required = [
        "LATTICE_ENDPOINT",
        "ENVIRONMENT_TOKEN",
        "SANDBOXES_TOKEN"
    ]

    for key in required:

        if not config.get(key):
            raise ValueError(f"Missing configuration: {key}")

    return config


def timestamp(value):
    """Convert datetime to an ISO UTC timestamp."""

    return value.isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")


def load_cot():
    """Load static CoT XML and refresh timestamps."""

    event = ET.fromstring(COT_FILE.read_text())

    now = datetime.now(timezone.utc)
    stale = now + timedelta(minutes=5)

    event.set("time", timestamp(now))
    event.set("start", timestamp(now))
    event.set("stale", timestamp(stale))

    return ET.tostring(event, encoding="unicode")


def transform_cot(cot_xml):
    """Transform CoT XML into Lattice JSON."""

    lattice_json = ctl.transform.cot_to_lattice(cot_xml)

    entity = json.loads(lattice_json)

    JSON_FILE.write_text(
        json.dumps(entity, indent=4)
    )

    return entity


def publish_entity(config):
    """Publish the generated entity using curl."""

    endpoint = config["LATTICE_ENDPOINT"]
    environment_token = config["ENVIRONMENT_TOKEN"]
    sandbox_token = config["SANDBOXES_TOKEN"]

    command = [
        "curl",
        "--request", "PUT",
        "--url", f"https://{endpoint}/api/v1/entities",
        "--header", "Content-Type: application/json",
        "--header", f"Authorization: Bearer {environment_token}",
        "--header", f"Anduril-Sandbox-Authorization: Bearer {sandbox_token}",
        "--connect-timeout", "10",
        "--max-time", "30",
        "--fail-with-body",
        "--silent",
        "--show-error",
        "--include",
        "--data-binary", f"@{JSON_FILE}"
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:

        print(result.stderr)

        raise RuntimeError(
            f"Lattice publication failed. "
            f"curl exit code: {result.returncode}"
        )

    print("Entity published successfully.")


def main():

    config = load_config()
    print("Loading CoT event...")

    cot_xml = load_cot()
    print(cot_xml)

    print("\nTransforming CoT to Lattice...")
    entity = transform_cot(cot_xml)
    print(json.dumps(entity, indent=4))

    print("\nPublishing entity to Lattice...")
    publish_entity(config)


if __name__ == "__main__":
    main()