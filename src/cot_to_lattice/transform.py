"""
William J Borom
"Wild Boar"
11DEC2026

"""

import xml.etree.ElementTree as ET

from datetime import datetime, timedelta, timezone

from .mappings import (
    cot_to_lattice_type,
    lattice_to_cot_type,
    cot_to_lattice_relation,
    lattice_to_cot_relation,
    cot_to_lattice_shape,
    lattice_to_cot_shape,
    cot_to_lattice_task,
    lattice_to_cot_task,
    cot_to_lattice_ontology,
    cot_to_lattice_milview
)



# --------------------------------------------------
# CoT to Lattice
# --------------------------------------------------

def cot_to_lattice(cot: str) -> dict:

    event = ET.fromstring(cot)

    cot_type = event.get("type", "")
    uid = event.get("uid")

    if cot_type.startswith("t-"):
        return cot_to_lattice_task(cot_type)


    point = event.find("point")
    contact = event.find("detail/contact")
    remarks = event.find("detail/remarks")

    if point is None:
        raise ValueError("Missing CoT point")

    if not uid:
        raise ValueError("Missing CoT UID")

    if contact is not None:
        callsign = contact.get("callsign", uid)

    else:
        callsign = uid

    if remarks is not None:
        description = remarks.text or ""

    else:
        description = ""

    # Common entity fields

    entity = {
        "entityId": uid,
        "isLive": True,

        "aliases": {
            "name": callsign
        },
        "description": description,
        "location": {
            "position": {
                "latitudeDegrees": float(point.get("lat")),
                "longitudeDegrees": float(point.get("lon"))
            }
        },

        "provenance": {
            "integrationName": "CoT to Lattice",
            "dataType": "CoT",
            "sourceUpdateTime": event.get("time"),
            "sourceDescription": description
        }
    }

    if event.get("stale"):
        entity["expiryTime"] = event.get("stale")

    # Atom entities

    if cot_type.startswith("a-"):

        entity["ontology"] = cot_to_lattice_ontology(
            cot_type
        )

        entity["milView"] = cot_to_lattice_milview(
            cot_type
        )

    # Drawing entities

    elif cot_type.startswith("u-d-"):

        geo_shape = cot_shape_to_lattice(event)

        entity["geoShape"] = geo_shape

        entity["ontology"] = {
            "template": "TEMPLATE_GEO"
        }

        entity["geoDetails"] = {
            "type": "GEO_TYPE_GENERAL"
        }

        if "polygon" in geo_shape:

            if "location" in entity:

                del entity["location"]

    # Entity relationships

    relationships = cot_relationships_to_lattice(event)

    if relationships:

        entity["relationships"] = {
            "relationships": relationships
        }

    return entity


# --------------------------------------------------
# Lattice to CoT
# --------------------------------------------------

def lattice_to_cot(entity: dict) -> str:

    uid = entity["entityId"]

    aliases = entity.get("aliases") or {}
    callsign = aliases.get("name", uid)

    remarks = entity.get("description") or ""

    location = entity.get("location") or {}
    position = location.get("position") or {}

    provenance = entity.get("provenance") or {}

    symbology = entity.get("symbology") or {}
    milstd = symbology.get("milStd2525C") or {}

    geo_shape = entity.get("geoShape") or {}

    # Determine geographic position

    if position:

        lat = position["latitudeDegrees"]
        lon = position["longitudeDegrees"]

    elif "polygon" in geo_shape:

        polygon = geo_shape["polygon"]

        positions = polygon["rings"][0]["positions"]

        vertices = [
            vertex["position"]
            for vertex in positions
        ]

        if len(vertices) > 1 and vertices[0] == vertices[-1]:

            vertices = vertices[:-1]

        if len(vertices) < 3:

            raise ValueError(
                "Polygon requires at least three vertices"
            )

        lat = sum(
            vertex["latitudeDegrees"]
            for vertex in vertices
        ) / len(vertices)

        lon = sum(
            vertex["longitudeDegrees"]
            for vertex in vertices
        ) / len(vertices)

    else:

        raise ValueError("Missing Lattice position")

    # Determine timestamps

    now = datetime.now(timezone.utc)

    timestamp = provenance.get(
        "sourceUpdateTime"
    ) or now.isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")

    stale = entity.get(
        "expiryTime"
    ) or (now + timedelta(minutes=5)).isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")

    # Determine event type

    if geo_shape:

        if "circle" in geo_shape:

            cot_type = lattice_to_cot_shape("circle")

        elif "ellipse" in geo_shape:

            cot_type = lattice_to_cot_shape("ellipse")

        elif "rectangle" in geo_shape:

            cot_type = lattice_to_cot_shape("rectangle")

        elif "polygon" in geo_shape:

            cot_type = lattice_to_cot_shape("polygon")

        else:

            raise ValueError("Unsupported geographic shape")

    else:

        cot_type = lattice_to_cot_type(
            milstd.get("sidc", "")
        )

    # Common CoT fields

    event = ET.Element(
        "event",
        {
            "version": "2.0",
            "uid": uid,
            "type": cot_type,
            "time": timestamp,
            "start": timestamp,
            "stale": stale,
            "how": "m-g"
        }
    )

    ET.SubElement(
        event,
        "point",
        {
            "lat": str(lat),
            "lon": str(lon),
            "hae": "9999999",
            "ce": "9999999",
            "le": "9999999"
        }
    )

    detail = ET.SubElement(event, "detail")

    ET.SubElement(
        detail,
        "contact",
        {
            "callsign": callsign
        }
    )

    ET.SubElement(
        detail,
        "remarks"
    ).text = remarks

    # Geographic shapes

    if geo_shape:

        lattice_shape_to_cot(
            geo_shape,
            detail
        )

    # Entity relationships

    relationships = entity.get("relationships") or {}

    if relationships:

        lattice_relationships_to_cot(
            relationships.get("relationships", []),
            detail
        )

    return ET.tostring(event, encoding="unicode")


# --------------------------------------------------
# CoT relationships to Lattice
# --------------------------------------------------

def cot_relationships_to_lattice(event) -> list:

    relationships = []

    for link in event.findall("detail/link"):

        related_uid = link.get("uid")
        relation = link.get("relation")

        if related_uid and relation:

            relationship = {
                "relatedEntityId": related_uid,

                "relationshipId": (
                    f"{event.get('uid')}:"
                    f"{related_uid}:"
                    f"{relation}"
                ),

                "relationshipType":
                    cot_to_lattice_relation(relation)
            }

            relationships.append(relationship)

    return relationships


# --------------------------------------------------
# Lattice relationships to CoT
# --------------------------------------------------

def lattice_relationships_to_cot(
    relationships: list,
    detail
):

    for relationship in relationships:

        related_uid = relationship.get("relatedEntityId")

        relationship_type = relationship.get(
            "relationshipType"
        )

        if related_uid and relationship_type:

            ET.SubElement(
                detail,
                "link",
                {
                    "uid": related_uid,

                    "relation": lattice_to_cot_relation(
                        relationship_type
                    )
                }
            )


# --------------------------------------------------
# CoT shapes to Lattice
# --------------------------------------------------

def cot_shape_to_lattice(event: ET.Element) -> dict:

    cot_type = event.get("type")

    # Circles and ellipses

    if cot_type in ("u-d-c-c", "u-d-c-e", "u-d-c"):

        ellipse = event.find("detail/shape/ellipse")

        if ellipse is None:

            raise ValueError("Missing CoT ellipse geometry")

        major = float(ellipse.get("major"))
        minor = float(ellipse.get("minor"))
        angle = float(ellipse.get("angle", 0))

        return {
            "ellipse": {
                "semiMajorAxisM": major,
                "semiMinorAxisM": minor,
                "orientationD": angle % 180
            }
        }

    # Rectangles and polygons

    elif cot_type in ("u-d-r", "u-d-f"):

        positions = []

        for link in event.findall("detail/link"):

            point = link.get("point")

            if point is not None:

                coordinates = point.split(",")

                lat = float(coordinates[0])
                lon = float(coordinates[1])

                positions.append({
                    "heightM": 0,
                    "position": {
                        "latitudeDegrees": lat,
                        "longitudeDegrees": lon,
                        "altitudeAglMeters": 0
                    }
                })

        if positions and positions[0] == positions[-1]:

            positions = positions[:-1]

        if len(positions) < 3:

            raise ValueError(
                "Polygon requires at least three vertices"
            )

        # Close the polygon

        positions.append(positions[0])

        return {
            "polygon": {
                "rings": [
                    {
                        "positions": positions
                    }
                ]
            }
        }

    else:

        raise ValueError(
            f"Unsupported CoT geometry: {cot_type}"
        )

# --------------------------------------------------
# Lattice shapes to CoT
# --------------------------------------------------

def lattice_shape_to_cot(
    geo_shape: dict,
    detail
):

    # Circle

    if "circle" in geo_shape:

        circle = geo_shape["circle"]

        radius = circle["radiusMeters"]

        shape = ET.SubElement(detail, "shape")

        ET.SubElement(
            shape,
            "ellipse",
            {
                "major": str(radius),
                "minor": str(radius),
                "angle": "0"
            }
        )

    # Ellipse

    elif "ellipse" in geo_shape:

        ellipse = geo_shape["ellipse"]

        shape = ET.SubElement(detail, "shape")

        ET.SubElement(
            shape,
            "ellipse",
            {
                "major": str(ellipse["semiMajorAxisM"]),
                "minor": str(ellipse["semiMinorAxisM"]),
                "angle": str(ellipse.get("orientationD", 0))
            }
        )

    # Polygon

    elif "polygon" in geo_shape:

        polygon = geo_shape["polygon"]

        for vertex in polygon["rings"][0]["positions"]:

            position = vertex["position"]

            lat = position["latitudeDegrees"]
            lon = position["longitudeDegrees"]

            ET.SubElement(
                detail,
                "link",
                {
                    "point": f"{lat},{lon}"
                }
            )

    # Rectangle

    elif "rectangle" in geo_shape:

        rectangle = geo_shape["rectangle"]

        for vertex in rectangle["vertices"]:

            latitude = vertex["latitudeDegrees"]
            longitude = vertex["longitudeDegrees"]

            ET.SubElement(
                detail,
                "link",
                {
                    "point": f"{latitude},{longitude}"
                }
            )

    else:

        raise ValueError("Unsupported Lattice geometry")