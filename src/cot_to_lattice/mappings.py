"""
William J Borom
"Wild Boar"
11DEC2026

"""

from pathlib import Path
from copy import deepcopy

import yaml


MAPPINGS_DIR = Path(__file__).resolve().parent / "mappings"


def load_mapping(filename):
    """Load a YAML mapping file."""

    with open(MAPPINGS_DIR / filename, encoding="utf-8") as file:
        return yaml.safe_load(file)


DISPOSITIONS = load_mapping("disposition.yaml")
CLASSIFICATIONS = load_mapping("classification.yaml")


def cot_to_lattice_type(cot_type):
    """Convert a CoT atom type into Lattice components."""

    segments = cot_type.split("-")

    if len(segments) < 3 or segments[0] != "a":
        raise ValueError(f"Unsupported CoT type: {cot_type}") #need to change this, dont want to raise error, just dont specify for lattice

    affiliation = segments[1]

    disposition = DISPOSITIONS.get(
        affiliation,
        DISPOSITIONS["."]
    )

    classification_segments = segments[2:]

    # Search from the most specific classification
    # to the least specific classification.
    while classification_segments:

        classification = "-".join(classification_segments)

        if classification in CLASSIFICATIONS:

            result = deepcopy(CLASSIFICATIONS[classification])

            result.setdefault("milView", {})
            result["milView"]["disposition"] = disposition

            return result

        classification_segments.pop()

    raise ValueError(
        f"No platform mapping found for CoT type: {cot_type}"
    )


def lattice_to_cot_type(entity):
    """Convert Lattice classification components into a CoT type."""

    ontology = entity.get("ontology", {})
    mil_view = entity.get("milView", {})

    disposition = mil_view.get("disposition")
    environment = mil_view.get("environment")

    platform_type = ontology.get("platformType")
    specific_type = ontology.get("specificType")
    template = ontology.get("template")

    affiliation = next(
        (
            key for key, value in DISPOSITIONS.items()
            if value == disposition
        ),
        "."
    )

    matches = []

    for classification, mapping in CLASSIFICATIONS.items():

        mapped_ontology = mapping.get("ontology", {})
        mapped_mil_view = mapping.get("milView", {})
        print(f"\nChecking classification: {classification}")

        print("Template:",
            repr(mapped_ontology.get("template")),
            repr(template))

        print("Platform:",
            repr(mapped_ontology.get("platformType")),
            repr(platform_type))

        print("Specific type:",
            repr(mapped_ontology.get("specificType")),
            repr(specific_type))

        print("Environment:",
            repr(mapped_mil_view.get("environment")),
            repr(environment))

        if mapped_ontology.get("template") != template:
            continue

        if mapped_ontology.get("platformType") != platform_type:
            continue

        if mapped_ontology.get("specificType") != specific_type:
            continue

        if mapped_mil_view.get("environment") != environment:
            continue

        matches.append(classification)

    if len(matches) == 1:
        return f"a-{affiliation}-{matches[0]}"

    if len(matches) > 1:
        raise ValueError(
            f"Ambiguous Lattice classification: {matches}"
        )

    raise ValueError(
        f"No CoT mapping found for platform: {platform_type}"
    )