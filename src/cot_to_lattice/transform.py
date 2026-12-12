
"""
William J Borom
"Wild Boar"
11DEC2026

This file converts cot xml to lattice entities and vice versa.

How to use?

import cot_to_lattice as ctl

entity = ctl.transform.cot_to_lattice(cot_xml_event)
event = ctl.transform.lattice_to_cot(lattice_json_entity)
"""
import json
from datetime import datetime, timedelta, timezone
import xml.etree.ElementTree as ET
from . import mappings
import re

ICON_LIFE=5

def timestamp(value=None):

    if value:
        # Normalize nanosecond precision to microsecond precision
        value = re.sub(r'(\.\d{6})\d+', r'\1', value)

        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    else:
        dt = datetime.now(timezone.utc)

    return dt.astimezone(timezone.utc).isoformat(
        timespec='milliseconds'
    ).replace('+00:00', 'Z')

def get_stale_time(time_generated):
    dt = datetime.fromisoformat(
        time_generated.replace('Z', '+00:00')
    ) + timedelta(minutes=ICON_LIFE)
    return timestamp(dt.isoformat())

def cot_to_lattice(cot_event_xml):

    '''start reading the xml'''
    event = ET.fromstring(cot_event_xml)
    uid = event.get('uid', '').strip()
    time_generated = timestamp(event.get('time'))
    stale_time = event.get('stale') or get_stale_time(time_generated)
    point = event.find('point')
    lat = float(point.attrib['lat'])
    lon = float(point.attrib['lon'])
    detail = event.find('detail')
    contact = detail.find('contact') if detail is not None else None
    remarks = detail.find('remarks') if detail is not None else None
    name = (contact.get('callsign') if contact is not None else None) or uid #I haven't seen a cot xml without this, but its crucial and if missing then lattice would not be right, I've often seen UID reused for the callsign, the callsign is also what populates the name on the GUI not the UID

    '''build lattice json'''
    position = {'latitudeDegrees': lat, 'longitudeDegrees': lon}
    description = f"CoT UID: {uid}; type: {event.get('type', 'unknown')}"
    if remarks is not None and remarks.text:
        description += f"; remarks: {remarks.text}"

    entity = {
        'entityId': uid,
        'expiryTime': timestamp(stale_time),
        'isLive': True, #won't show up on lattice entities table without this
        'aliases': {
            'name': name
        },
        'description': remarks or name,
        'location': {'position': position},
        'provenance': { #won't show up on lattice map without this
            'integrationName': 'CoT XML',
            'dataType': 'CoT',
            'sourceUpdateTime': time_generated,
            'sourceDescription': description,
        },
    }
    entity.update(
    mappings.cot_to_lattice_type(event.get("type"))
    )
    return json.dumps(entity)

def lattice_to_cot(lattice_json_entity):

    '''load the json'''
    entity = json.loads(lattice_json_entity)

    '''extract values'''
    uid = entity['entityId'] #entityID is the unique identifier in Lattice like UID in TAK
    position = entity['location']['position']
    lat = float(position['latitudeDegrees'])
    lon = float(position['longitudeDegrees'])
    provenance = entity.get('provenance') or {} #I don't know enough about lattice to confirm this value is always present
    time_generated = timestamp(provenance.get('sourceUpdateTime')) #last known time updated
    stale_time = timestamp(entity.get('expiryTime') or get_stale_time(time_generated)) #tak has to have a stale time in the cot message, not sure if this is always present in lattice
    cot_type = mappings.lattice_to_cot_type(entity)

    '''add values to cot message'''
    event = ET.Element('event', version='2.0', uid=uid, type=cot_type, time=time_generated, start=time_generated, stale=stale_time, how='m-g')
    ET.SubElement(event, 'point', lat=str(lat), lon=str(lon), hae='9999999', ce='9999999', le='9999999')
    detail = ET.SubElement(event, 'detail')
    ET.SubElement(detail, 'contact', callsign=str((entity.get('aliases') or {}).get('name') or uid))
    ET.SubElement(detail, 'remarks').text = str(entity.get('description') or '')
    return ET.tostring(event, encoding='unicode')
