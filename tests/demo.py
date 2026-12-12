"""
William J Borom
"Wild Boar"
11DEC2026

"""

import json
import cot_to_lattice as ctl
from pathlib import Path

EXAMPLES_DIR = Path(__file__).resolve().parent / 'examples'

# CoT to Lattice
with open(EXAMPLES_DIR / 'cot_event.xml', 'r') as f:
    cot_event = f.read()

entity = ctl.transform.cot_to_lattice(cot_event)

print('\n--- CoT to Lattice ---\n')
print(json.dumps(json.loads(entity), indent=4))

# Lattice to CoT
with open(EXAMPLES_DIR / 'lattice_entity.json', 'r') as f:
    lattice_entity = f.read()

event = ctl.transform.lattice_to_cot(lattice_entity)

print('\n--- Lattice to CoT ---\n')
print(event)

# Round-trip transformation
print('\n--- CoT to Lattice to CoT ---\n')
print(ctl.transform.lattice_to_cot(entity))