#!/usr/bin/env python

import subprocess
import re

def scan():
    """
    Scans the network for all connected devices by reading the system's ARP table.
    :return: A list of dictionaries, where each dictionary contains the IP and MAC address of a device.
    """
    try:
        # Execute the "arp -a" command and capture the output.
        # This command works on Windows, Linux, and macOS.
        arp_output = subprocess.check_output("arp -a", shell=True, stderr=subprocess.DEVNULL).decode('utf-8')
    except subprocess.CalledProcessError:
        # arp command might not be available or fail.
        return []

    clients_list = []

    # This regex finds IP and MAC addresses in the 'arp -a' output.
    # It looks for patterns like '(192.168.1.1) at 00:1a:2b:3c:4d:5e' or with hyphens.
    pattern = re.compile(r"\((?P<ip>[\d\.]+)\)\s+at\s+(?P<mac>(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2})")

    found_clients = re.finditer(pattern, arp_output)

    for match in found_clients:
        # Standardize MAC to use colons and be lowercase
        mac_address = match.group('mac').replace('-', ':').lower()
        clients_list.append({"ip": match.group('ip'), "mac": mac_address})

    return clients_list
