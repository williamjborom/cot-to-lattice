# CoT to Lattice

A lightweight Python library for bidirectional translation between Cursor on Target (CoT) XML messages and Anduril Lattice JSON entities.

Developed by William J Borom ("Wild Boar").

<p align="center">
  <img src="docs/images/lattice_screenshot.png" width="48%">
</p>

## Installation

```bash
pip install cot-to-lattice
```

## Usage

### CoT to Lattice

```python
import cot_to_lattice as ctl

lattice_entity = ctl.transform.cot_to_lattice(cot_xml_event)
```

### Lattice to CoT

```python
import cot_to_lattice as ctl

cot_event = ctl.transform.lattice_to_cot(lattice_json_entity)
```

## Features

- Bidirectional CoT XML and Lattice JSON transformation.
- YAML-based classification and disposition mappings.
- Extensible platform and environment classifications.
- No TAK Server or Lattice credentials required for transformation.
- Live Lattice integration examples available in the GitHub repository.

## Development

```bash
git clone https://github.com/williamjborom/cot-to-lattice.git
cd cot-to-lattice
pip install -e .
```

## Requirements

- Python 3.9+
- PyYAML

## Disclaimer

This is an independent, open-source project and is not officially affiliated with Anduril Industries or the TAK Product Center.

## License

Released under the MIT License.
