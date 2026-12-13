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

## Icon Conversion

This still needs some work, I can't quite get the MILSTD2525 mapping to work correctly from TAK/CoT to Lattice. For now, I have defaulted to plotting all icons as a generic geo.

<p align="center">
  <img src="docs/images/generic_geo.png" width="48%">
</p>

## Shape Conversion

I have tested the shape conversion with reactangle, polygon, circle, and ellipse. The following image shows CoT messages containing a shape being plotted in Lattice. This is just transforming coordinates for now, there's potentially other information that could be carried over like outlines and fills.

<p align="center">
  <img src="docs/images/lattice _shapes_from_cot.png" width="48%">
</p>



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
