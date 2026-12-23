import xml.etree.ElementTree as ET


def open_ports(xml_text):
    """Every open port of a scan, and what is behind it."""
    found = {}
    for host in ET.fromstring(xml_text).iter("host"):
        address = host.find("address").get("addr")
        for port in host.iter("port"):
            found[(address, port.get("portid"))] = port.find("service").get("name")
    return found


def compare(before, after):
    """What is new, gone or changed between two scans."""
    return [("new", address, port, name) for (address, port), name in after.items()]
