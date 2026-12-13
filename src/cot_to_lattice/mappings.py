"""
William J Borom
"Wild Boar"
11DEC2026

"""


# --------------------------------------------------
# Entity type mapping
# --------------------------------------------------

def cot_to_lattice_type(cot_type: str) -> str:

    if cot_type.startswith("a-"):
        return cot_type

    else:
        raise ValueError(f"Unsupported CoT type: {cot_type}")


def lattice_to_cot_type(sidc: str) -> str:

    if not sidc:
        return "a-u-G"

    elif sidc.startswith("a-"):
        return sidc

    else:
        raise ValueError(f"Unsupported SIDC: {sidc}")


# --------------------------------------------------
# Relationship mapping
# --------------------------------------------------

def cot_to_lattice_relation(relation: str) -> dict:

    if relation == "p-p":
        raise NotImplementedError("p-p relationship mapping")

    elif relation == "p-c":
        raise NotImplementedError("p-c relationship mapping")

    elif relation == "c-p":
        raise NotImplementedError("c-p relationship mapping")

    else:
        raise ValueError(f"Unsupported CoT relation: {relation}")


def lattice_to_cot_relation(relationship_type: dict) -> str:

    if not relationship_type:
        raise ValueError("Missing Lattice relationship type")

    else:
        raise NotImplementedError("Lattice relationship mapping")


# --------------------------------------------------
# Shape mapping
# --------------------------------------------------

def cot_to_lattice_shape(
    cot_type: str,
    major: float = None,
    minor: float = None
) -> str:

    if cot_type in ("u-d-c-c", "u-d-c-e", "u-d-c"):

        return "ellipse"

    elif cot_type == "u-d-r":

        return "polygon"

    elif cot_type == "u-d-f":

        return "polygon"

    else:

        raise ValueError(
            f"Unsupported CoT shape: {cot_type}"
        )

def lattice_to_cot_shape(shape_type: str) -> str:

    if shape_type == "circle":
        return "u-d-c-c"

    elif shape_type == "ellipse":
        return "u-d-c-e"

    elif shape_type == "rectangle":
        return "u-d-r"

    elif shape_type == "polygon":
        return "u-d-f"

    else:
        raise ValueError(f"Unsupported Lattice shape: {shape_type}")


# --------------------------------------------------
# Task mapping
# --------------------------------------------------

def cot_to_lattice_task(cot_type: str) -> dict:

    raise NotImplementedError(
        f"CoT task mapping: {cot_type}"
    )


def lattice_to_cot_task(task_type: dict) -> str:

    raise NotImplementedError(
        "Lattice task mapping"
    )

# --------------------------------------------------
# Ontology mapping
# --------------------------------------------------


def cot_to_lattice_ontology(cot_type: str) -> dict:

    if cot_type.startswith("a-"):

        return {
            "template": "TEMPLATE_TRACK",
        }

    else:

        raise ValueError(
            f"Unsupported CoT ontology: {cot_type}"
        )

# --------------------------------------------------
# MilView mapping
# --------------------------------------------------

def cot_to_lattice_milview(cot_type: str) -> dict:

    if cot_type.startswith("a-f-"):

        return {
            "disposition": "DISPOSITION_FRIENDLY"
        }

    elif cot_type.startswith("a-h-"):

        return {
            "disposition": "DISPOSITION_HOSTILE"
        }

    elif cot_type.startswith("a-n-"):

        return {
            "disposition": "DISPOSITION_NEUTRAL"
        }

    elif cot_type.startswith("a-u-"):

        return {
            "disposition": "DISPOSITION_UNKNOWN"
        }

    else:

        raise ValueError(
            f"Unsupported CoT disposition: {cot_type}"
        )