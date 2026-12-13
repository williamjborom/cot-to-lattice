"""
William J Borom
"Wild Boar"
11DEC2026

"""

import pytest

from cot_to_lattice.mappings import (
    cot_to_lattice_type,
    lattice_to_cot_type,
)


@pytest.mark.parametrize("cot_type", [
    "a-n-G",
    "a-f-G",
    "a-u-G",
    "a-n-G-U",
    "a-f-G-E",
])
def test_cot_to_lattice_type(cot_type):
    assert cot_to_lattice_type(cot_type) == cot_type


@pytest.mark.parametrize("sidc", [
    "a-n-G",
    "a-f-G",
    "a-u-G",
    "a-n-G-U",
    "a-f-G-E",
])
def test_lattice_to_cot_type(sidc):
    assert lattice_to_cot_type(sidc) == sidc


def test_type_roundtrip():
    original = "a-n-G"

    sidc = cot_to_lattice_type(original)
    result = lattice_to_cot_type(sidc)

    assert result == original