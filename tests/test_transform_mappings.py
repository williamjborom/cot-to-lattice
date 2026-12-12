"""
William J Borom
"Wild Boar"
11DEC2026

"""

import unittest
import json
import xml.etree.ElementTree as ET

import cot_to_lattice as ctl


def create_cot_event(cot_type):
    """Generate a complete CoT XML test event."""

    return f"""
    <event version="2.0"
           uid="test-001"
           type="{cot_type}"
           time="2026-12-12T12:00:00.000Z"
           start="2026-12-12T12:00:00.000Z"
           stale="2026-12-12T12:05:00.000Z"
           how="m-g">

        <point lat="33.8121"
               lon="-117.9190"
               hae="100"
               ce="9999999"
               le="9999999"/>

        <detail>
            <contact callsign="Test Entity"/>
            <remarks>Transformation test</remarks>
        </detail>

    </event>
    """


def create_lattice_entity(
    disposition="DISPOSITION_FRIENDLY",
    environment="ENVIRONMENT_AIR",
    platform_type="Airplane"
):
    """Generate a complete Lattice JSON test entity."""

    return json.dumps({
        "entityId": "test-001",
        "expiryTime": "2026-12-12T12:05:00.000Z",
        "isLive": True,
        "description": {
            "name": "Test Entity"
        },
        "ontology": {
            "template": "TEMPLATE_TRACK",
            "platformType": platform_type
        },
        "milView": {
            "disposition": disposition,
            "environment": environment
        },
        "location": {
            "position": {
                "latitudeDegrees": 33.8121,
                "longitudeDegrees": -117.9190
            }
        },
        "provenance": {
            "integrationName": "Unit Test",
            "dataType": "Synthetic",
            "sourceUpdateTime": "2026-12-12T12:00:00.000Z",
            "sourceDescription": "Transformation test"
        }
    })


class TestTransformMappings(unittest.TestCase):

    # ----------------------------------------
    # CoT to Lattice Tests
    # ----------------------------------------

    def test_friendly_air_entity(self):

        cot = create_cot_event("a-f-A")

        result = json.loads(
            ctl.transform.cot_to_lattice(cot)
        )

        self.assertEqual(
            result["ontology"]["template"],
            "TEMPLATE_TRACK"
        )

        self.assertEqual(
            result["ontology"]["platformType"],
            "Airplane"
        )

        self.assertEqual(
            result["milView"]["environment"],
            "ENVIRONMENT_AIR"
        )

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_FRIENDLY"
        )

    def test_hostile_air_entity(self):

        cot = create_cot_event("a-h-A")

        result = json.loads(
            ctl.transform.cot_to_lattice(cot)
        )

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_HOSTILE"
        )

    def test_neutral_ground_entity(self):

        cot = create_cot_event("a-n-G")

        result = json.loads(
            ctl.transform.cot_to_lattice(cot)
        )

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_NEUTRAL"
        )

        self.assertEqual(
            result["milView"]["environment"],
            "ENVIRONMENT_GROUND"
        )

        self.assertTrue(
            result["ontology"]["platformType"]
        )

    def test_unknown_entity(self):

        cot = create_cot_event("a-.-A")

        result = json.loads(
            ctl.transform.cot_to_lattice(cot)
        )

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_UNKNOWN"
        )

    def test_hierarchical_classification(self):

        cot = create_cot_event("a-f-G-U")

        result = json.loads(
            ctl.transform.cot_to_lattice(cot)
        )

        self.assertEqual(
            result["milView"]["environment"],
            "ENVIRONMENT_GROUND"
        )

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_FRIENDLY"
        )

        self.assertTrue(
            result["ontology"]["platformType"]
        )

    def test_entity_metadata_preserved(self):

        cot = create_cot_event("a-f-A")

        result = json.loads(
            ctl.transform.cot_to_lattice(cot)
        )

        self.assertEqual(
            result["entityId"],
            "test-001"
        )

        self.assertEqual(
            result["description"]["name"],
            "Test Entity"
        )

        self.assertAlmostEqual(
            result["location"]["position"]["latitudeDegrees"],
            33.8121
        )

        self.assertAlmostEqual(
            result["location"]["position"]["longitudeDegrees"],
            -117.9190
        )

        self.assertEqual(
            result["expiryTime"],
            "2026-12-12T12:05:00.000Z"
        )

    # ----------------------------------------
    # Lattice to CoT Tests
    # ----------------------------------------

    def test_friendly_airplane_to_cot(self):

        lattice = create_lattice_entity()

        result = ET.fromstring(
            ctl.transform.lattice_to_cot(lattice)
        )

        self.assertEqual(
            result.get("type"),
            "a-f-A"
        )

    def test_hostile_airplane_to_cot(self):

        lattice = create_lattice_entity(
            disposition="DISPOSITION_HOSTILE"
        )

        result = ET.fromstring(
            ctl.transform.lattice_to_cot(lattice)
        )

        self.assertEqual(
            result.get("type"),
            "a-h-A"
        )

    def test_neutral_airplane_to_cot(self):

        lattice = create_lattice_entity(
            disposition="DISPOSITION_NEUTRAL"
        )

        result = ET.fromstring(
            ctl.transform.lattice_to_cot(lattice)
        )

        self.assertEqual(
            result.get("type"),
            "a-n-A"
        )

    def test_unknown_airplane_to_cot(self):

        lattice = create_lattice_entity(
            disposition="DISPOSITION_UNKNOWN"
        )

        result = ET.fromstring(
            ctl.transform.lattice_to_cot(lattice)
        )

        self.assertEqual(
            result.get("type"),
            "a-.-A"
        )

    def test_cot_metadata_preserved(self):

        lattice = create_lattice_entity()

        result = ET.fromstring(
            ctl.transform.lattice_to_cot(lattice)
        )

        self.assertEqual(
            result.get("uid"),
            "test-001"
        )

        self.assertEqual(
            result.find("detail/contact").get("callsign"),
            "Test Entity"
        )

        self.assertAlmostEqual(
            float(result.find("point").get("lat")),
            33.8121
        )

        self.assertAlmostEqual(
            float(result.find("point").get("lon")),
            -117.9190
        )

    # ----------------------------------------
    # Round-Trip Transformation Tests
    # ----------------------------------------

    def test_cot_lattice_cot_round_trip(self):

        cot_types = [
            "a-f-A",
            "a-h-A",
            "a-n-A",
            "a-.-A",
            "a-f-G",
            "a-h-G",
            "a-n-G",
            "a-.-G"
        ]

        for cot_type in cot_types:

            with self.subTest(cot_type=cot_type):

                original = create_cot_event(cot_type)

                lattice = ctl.transform.cot_to_lattice(
                    original
                )

                cot = ctl.transform.lattice_to_cot(
                    lattice
                )

                result = ET.fromstring(cot)

                self.assertEqual(
                    result.get("type"),
                    cot_type
                )

    def test_lattice_cot_lattice_round_trip(self):

        original = create_lattice_entity()

        cot = ctl.transform.lattice_to_cot(
            original
        )

        lattice = ctl.transform.cot_to_lattice(
            cot
        )

        original_entity = json.loads(original)
        result = json.loads(lattice)

        self.assertEqual(
            result["ontology"],
            original_entity["ontology"]
        )

        self.assertEqual(
            result["milView"],
            original_entity["milView"]
        )

        self.assertEqual(
            result["entityId"],
            original_entity["entityId"]
        )

    def test_hierarchical_round_trip(self):

        original = create_cot_event("a-f-G-U")

        lattice = ctl.transform.cot_to_lattice(
            original
        )

        cot = ctl.transform.lattice_to_cot(
            lattice
        )

        result = ET.fromstring(cot)

        # Unit classification is currently ignored.
        self.assertEqual(
            result.get("type"),
            "a-f-G"
        )

    # ----------------------------------------
    # Error Handling Tests
    # ----------------------------------------

    def test_unsupported_cot_type(self):

        cot = create_cot_event("b-m-p-s-p-i")

        with self.assertRaises(ValueError):

            ctl.transform.cot_to_lattice(cot)

    def test_unsupported_cot_classification(self):

        cot = create_cot_event("a-f-INVALID")

        with self.assertRaises(ValueError):

            ctl.transform.cot_to_lattice(cot)

    def test_unsupported_lattice_platform(self):

        lattice = create_lattice_entity(
            platform_type="INVALID_PLATFORM"
        )

        with self.assertRaises(ValueError):

            ctl.transform.lattice_to_cot(lattice)


if __name__ == "__main__":
    unittest.main(verbosity=2)