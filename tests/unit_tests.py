"""
William J Borom
"Wild Boar"
11DEC2026

"""

import unittest
import json
import xml.etree.ElementTree as ET
import cot_to_lattice as ctl


COT_XML = """
<event version="2.0"
       uid="demo-001"
       type="a-n-G"
       time="2026-12-12T12:00:00.000Z"
       start="2026-12-12T12:00:00.000Z"
       stale="2026-12-12T12:05:00.000Z"
       how="m-g">
    <point lat="33.8121"
           lon="-117.9190"
           hae="0"
           ce="9999999"
           le="9999999"/>
    <detail>
        <contact callsign="Demo Attraction"/>
        <remarks>Wait time: 25 minutes</remarks>
    </detail>
</event>
"""

LATTICE_JSON = json.dumps({
    "entityId": "demo-002",
    "expiryTime": "2026-12-12T12:05:00.000Z",
    "isLive": True,
    "description": {
        "name": "Demo Observation Point"
    },
    "location": {
        "position": {
            "latitudeDegrees": 33.8135,
            "longitudeDegrees": -117.9180
        }
    },
    "provenance": {
        "integrationName": "Demo Integration",
        "dataType": "Synthetic",
        "sourceUpdateTime": "2026-12-12T12:00:00.000Z",
        "sourceDescription": "Synthetic geographic entity"
    }
})


class TestTransform(unittest.TestCase):

    def test_cot_to_lattice(self):

        entity = json.loads(
            ctl.transform.cot_to_lattice(COT_XML)
        )

        self.assertEqual(entity['entityId'], 'demo-001')
        self.assertEqual(
            entity['description']['name'],
            'Demo Attraction'
        )
        self.assertTrue(entity['isLive'])

        position = entity['location']['position']

        self.assertAlmostEqual(
            position['latitudeDegrees'], 33.8121
        )
        self.assertAlmostEqual(
            position['longitudeDegrees'], -117.9190
        )

        self.assertEqual(
            entity['expiryTime'],
            '2026-12-12T12:05:00.000Z'
        )

        self.assertIn(
            'Wait time: 25 minutes',
            entity['provenance']['sourceDescription']
        )

    def test_lattice_to_cot(self):

        event = ET.fromstring(
            ctl.transform.lattice_to_cot(LATTICE_JSON)
        )

        self.assertEqual(event.get('uid'), 'demo-002')
        self.assertEqual(event.get('version'), '2.0')
        self.assertEqual(event.get('type'), 'a-u-G')

        point = event.find('point')

        self.assertAlmostEqual(
            float(point.get('lat')), 33.8135
        )
        self.assertAlmostEqual(
            float(point.get('lon')), -117.9180
        )

        contact = event.find('detail/contact')

        self.assertEqual(
            contact.get('callsign'),
            'Demo Observation Point'
        )

        self.assertEqual(
            event.get('stale'),
            '2026-12-12T12:05:00.000Z'
        )

    def test_round_trip(self):

        entity = ctl.transform.cot_to_lattice(COT_XML)
        event = ctl.transform.lattice_to_cot(entity)

        original = ET.fromstring(COT_XML)
        converted = ET.fromstring(event)

        self.assertEqual(
            original.get('uid'),
            converted.get('uid')
        )

        self.assertEqual(
            original.get('time'),
            converted.get('time')
        )

        self.assertEqual(
            original.get('stale'),
            converted.get('stale')
        )

        for coordinate in ('lat', 'lon'):
            self.assertAlmostEqual(
                float(original.find('point').get(coordinate)),
                float(converted.find('point').get(coordinate))
            )

        self.assertEqual(
            original.find('detail/contact').get('callsign'),
            converted.find('detail/contact').get('callsign')
        )

    def test_missing_cot_detail(self):

        event = ET.fromstring(COT_XML)
        event.remove(event.find('detail'))

        entity = json.loads(
            ctl.transform.cot_to_lattice(
                ET.tostring(event, encoding='unicode')
            )
        )

        self.assertEqual(
            entity['description']['name'],
            'demo-001'
        )

    def test_missing_cot_stale(self):

        event = ET.fromstring(COT_XML)
        del event.attrib['stale']

        entity = json.loads(
            ctl.transform.cot_to_lattice(
                ET.tostring(event, encoding='unicode')
            )
        )

        self.assertEqual(
            entity['expiryTime'],
            '2026-12-12T12:05:00.000Z'
        )

    def test_missing_lattice_expiry(self):

        entity = json.loads(LATTICE_JSON)
        del entity['expiryTime']

        event = ET.fromstring(
            ctl.transform.lattice_to_cot(
                json.dumps(entity)
            )
        )

        self.assertEqual(
            event.get('stale'),
            '2026-12-12T12:05:00.000Z'
        )

    def test_missing_lattice_description(self):

        entity = json.loads(LATTICE_JSON)
        del entity['description']

        event = ET.fromstring(
            ctl.transform.lattice_to_cot(
                json.dumps(entity)
            )
        )

        self.assertEqual(
            event.find('detail/contact').get('callsign'),
            'demo-002'
        )

    def test_timestamp_normalization(self):

        result = ctl.transform.timestamp(
            '2026-12-12T02:00:00-10:00'
        )

        self.assertEqual(
            result,
            '2026-12-12T12:00:00.000Z'
        )

    def test_stale_time(self):

        result = ctl.transform.get_stale_time(
            '2026-12-12T12:00:00.000Z'
        )

        self.assertEqual(
            result,
            '2026-12-12T12:05:00.000Z'
        )

    def test_invalid_xml(self):

        with self.assertRaises(ET.ParseError):
            ctl.transform.cot_to_lattice('invalid XML')

    def test_invalid_json(self):

        with self.assertRaises(json.JSONDecodeError):
            ctl.transform.lattice_to_cot('invalid JSON')

    def test_timestamp_without_timezone(self):

        with self.assertRaises(ValueError):
            ctl.transform.timestamp('2026-12-12T12:00:00')


if __name__ == '__main__':
    unittest.main(verbosity=2)
