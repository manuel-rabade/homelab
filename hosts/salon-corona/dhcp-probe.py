#!/usr/bin/env python3
"""Send one DHCPDISCOVER asking for option 121 and print the offer.

Only a DISCOVER is sent (never a REQUEST), so the server allocates no lease.
A fake, locally administered MAC keeps the probe apart from the host's own.
Needs root: it binds UDP port 68 and the interface.
Run from a host on the LAN with a static IP, so no DHCP client holds port 68.
Usage: sudo python3 dhcp-probe.py <interface>
"""
import os
import socket
import struct
import sys

IFACE = sys.argv[1] if len(sys.argv) > 1 else "eth0"
MAC = bytes.fromhex("020000000001")
XID = os.urandom(4)
WANTED = [1, 3, 6, 15, 121]  # mask, router, DNS, domain, classless routes


def build_discover():
    pkt = struct.pack("!BBBB", 1, 1, 6, 0) + XID
    pkt += struct.pack("!HH", 0, 0x8000)  # secs, broadcast flag
    pkt += bytes(16)  # ciaddr, yiaddr, siaddr, giaddr
    pkt += MAC + bytes(10) + bytes(64) + bytes(128)  # chaddr, sname, file
    pkt += bytes([99, 130, 83, 99])  # magic cookie
    pkt += bytes([53, 1, 1])  # DHCPDISCOVER
    pkt += bytes([55, len(WANTED)] + WANTED)  # parameter request list
    pkt += bytes([255])
    return pkt


def parse_options(data):
    opts, i = {}, 240
    while i < len(data) and data[i] != 255:
        if data[i] == 0:
            i += 1
            continue
        code, length = data[i], data[i + 1]
        opts[code] = data[i + 2:i + 2 + length]
        i += 2 + length
    return opts


def decode_121(raw):
    routes, i = [], 0
    while i < len(raw):
        width = raw[i]
        size = (width + 7) // 8
        dest = raw[i + 1:i + 1 + size] + bytes(4 - size)
        gw = raw[i + 1 + size:i + 5 + size]
        routes.append(f"{socket.inet_ntoa(dest)}/{width} via {socket.inet_ntoa(gw)}")
        i += 5 + size
    return routes


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, IFACE.encode())
sock.bind(("", 68))
sock.settimeout(5)
sock.sendto(build_discover(), ("255.255.255.255", 67))

try:
    while True:
        data, addr = sock.recvfrom(1500)
        if len(data) > 240 and data[4:8] == XID:
            break
except socket.timeout:
    sys.exit("No offer received")

opts = parse_options(data)
print("Offer from:", addr[0])
print("IP offered:", socket.inet_ntoa(data[16:20]))
if 3 in opts:
    print("Router (3):", socket.inet_ntoa(opts[3][:4]))
if 121 in opts:
    for route in decode_121(opts[121]):
        print("Classless route (121):", route)
else:
    print("Option 121 not in the offer")
