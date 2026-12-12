"""
William J Borom
"Wild Boar"
11DEC2026

"""

import unittest
from copy import deepcopy

from cot_to_lattice import mappings


class TestMappings(unittest.TestCase):


    def test_friendly_disposition(self):
        result = mappings.cot_to_lattice_type("a-f-A")

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_FRIENDLY"
        )

    def test_hostile_disposition(self):
        result = mappings.cot_to_lattice_type("a-h-A")

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_HOSTILE"
        )

    def test_neutral_disposition(self):
        result = mappings.cot_to_lattice_type("a-n-A")

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_NEUTRAL"
        )

    def test_unknown_disposition(self):
        result = mappings.cot_to_lattice_type("a-.-A")

        self.assertEqual(
            result["milView"]["disposition"],
            "DISPOSITION_UNKNOWN"
        )


    def test_air_environment(self):
        result = mappings.cot_to_lattice_type("a-f-A")

        self.assertEqual(
            result["milView"]["environment"],
            "ENVIRONMENT_AIR"
        )

    def test_ground_environment(self):
        result = mappings.cot_to_lattice_type("a-f-G")

        self.assertEqual(
            result["milView"]["environment"],
            "ENVIRONMENT_GROUND"
        )

    def test_track_template(self):
        result = mappings.cot_to_lattice_type("a-f-A")

        self.assertEqual(
            result["ontology"]["template"],
            "TEMPLATE_TRACK"
        )

    def test_air_platform(self):
        result = mappings.cot_to_lattice_type("a-f-A")

        self.assertEqual(
            result["ontology"]["platformType"],
            "Airplane"
        )

    def test_ground_platform(self):
        result = mappings.cot_to_lattice_type("a-f-G")

        self.assertTrue(
            result["ontology"]["platformType"]
        )


    def test_hierarchical_fallback(self):
        result = mappings.cot_to_lattice_type(
            "a-f-A-TEST"
        )

        expected = mappings.cot_to_lattice_type(
            "a-f-A"
        )

        self.assertEqual(result, expected)

    def test_lattice_to_cot_air(self):
        entity = {
            "ontology": {
                "template": "TEMPLATE_TRACK",
                "platformType": "Airplane"
            },
            "milView": {
                "disposition": "DISPOSITION_FRIENDLY",
                "environment": "ENVIRONMENT_AIR"
            }
        }

        result = mappings.lattice_to_cot_type(entity)

        self.assertEqual(result, "a-f-A")

    def test_reverse_unknown_disposition(self):
        entity = {
            "ontology": {
                "template": "TEMPLATE_TRACK",
                "platformType": "Airplane"
            },
            "milView": {
                "disposition": "DISPOSITION_UNKNOWN",
                "environment": "ENVIRONMENT_AIR"
            }
        }

        result = mappings.lattice_to_cot_type(entity)

        self.assertEqual(result, "a-.-A")


    def test_round_trip(self):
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

                lattice = mappings.cot_to_lattice_type(
                    cot_type
                )

                result = mappings.lattice_to_cot_type(
                    lattice
                )

                self.assertEqual(result, cot_type)

    def test_non_atom_type(self):
        with self.assertRaises(ValueError):
            mappings.cot_to_lattice_type("b-m-p-s-p-i")

    def test_invalid_cot_type(self):
        with self.assertRaises(ValueError):
            mappings.cot_to_lattice_type("a-f")

    def test_unsupported_classification(self):
        with self.assertRaises(ValueError):
            mappings.cot_to_lattice_type(
                "a-f-INVALID"
            )

    def test_unsupported_lattice_platform(self):
        entity = {
            "ontology": {
                "template": "TEMPLATE_TRACK",
                "platformType": "INVALID_PLATFORM"
            },
            "milView": {
                "disposition": "DISPOSITION_FRIENDLY",
                "environment": "ENVIRONMENT_AIR"
            }
        }

        with self.assertRaises(ValueError):
            mappings.lattice_to_cot_type(entity)


    def test_all_classifications_have_platform(self):

        for key, classification in (
            mappings.CLASSIFICATIONS.items()
        ):

            with self.subTest(classification=key):

                ontology = classification["ontology"]

                self.assertIn("platformType", ontology)
                self.assertTrue(ontology["platformType"])

    def test_all_classifications_have_environment(self):

        for key, classification in (
            mappings.CLASSIFICATIONS.items()
        ):

            with self.subTest(classification=key):

                mil_view = classification["milView"]

                self.assertIn("environment", mil_view)
                self.assertTrue(mil_view["environment"])

    def test_registry_not_modified(self):

        original = deepcopy(mappings.CLASSIFICATIONS)

        result = mappings.cot_to_lattice_type("a-f-A")

        result["ontology"]["platformType"] = "MODIFIED"

        self.assertEqual(
            mappings.CLASSIFICATIONS,
            original
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)