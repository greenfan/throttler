#!/bin/bash
# www.github.com/greenfan
# www.russelldwyer.com
#uncomment BELOW LINES 4-10 on how to remove client blockers
#iptables -D INPUT  -s 10.1.0.11/32 -m statistic --mode random --probability 0.98 -j DROP
#iptables -D FORWARD -s 10.1.0.11/32 -m statistic --mode random --probability 0.98 -j DROP
#iptables -D INPUT  -s 10.1.0.11/32 -m limit --limit 7/min --limit-burst 1 -j ACCEPT
#iptables -D FORWARD -s 10.1.0.11/32 -m limit --limit 7/min --limit-burst 1 -j ACCEPT
#iptables -D INPUT  -s 10.1.0.11/32 -j DROP
#iptables -D FORWARD -s 10.1.0.11/32 -j DROP
#
#
#replicate lines below  to implement 80kbps throttle limit for a client
# Limit 10.1.0.11 to ~10 KB/s (80 kbit/s)
#tc qdisc add dev br-lan root handle 1: htb default 12
#tc class add dev br-lan parent 1: classid 1:1 htb rate 100mbit
#tc class add dev br-lan parent 1:1 classid 1:11 htb rate 80kbit ceil 80kbit
#tc filter add dev br-lan protocol ip parent 1: prio 1 u32 match ip src 10.1.0.11 flowid 1:11
#
#
# throttler is an openwrt client network bandwidth throttle and connection timeout utility
# variables and init below
#
# End of Header
#

import sys
import subprocess

if len(sys.argv) != 2:
    print(f"Usage: {sys.argv[0]} <IP/CIDR>")
    sys.exit(1)

ip = sys.argv[1]

# Extremely aggressive rules to make connections hang and timeout
rules = [
    # 1. Drop 98% of packets randomly (causes constant retransmits)
    ["iptables", "-A", "INPUT",  "-s", ip, "-m", "statistic", "--mode", "random", "--probability", "0.98", "-j", "DROP"],
    ["iptables", "-A", "FORWARD", "-s", ip, "-m", "statistic", "--mode", "random", "--probability", "0.98", "-j", "DROP"],

    # 2. Rate limit the remaining 2% to almost nothing (1 packet every 8 seconds)
    ["iptables", "-A", "INPUT",  "-s", ip, "-m", "limit", "--limit", "7/min", "--limit-burst", "1", "-j", "ACCEPT"],
    ["iptables", "-A", "FORWARD", "-s", ip, "-m", "limit", "--limit", "7/min", "--limit-burst", "1", "-j", "ACCEPT"],
    ["iptables", "-A", "INPUT",  "-s", ip, "-j", "DROP"],
    ["iptables", "-A", "FORWARD", "-s", ip, "-j", "DROP"],
]

for rule in rules:
    subprocess.run(rule, check=True)

print(f"[+] Heavy throttle + hang mode enabled for {ip}")
print("    → 98% random drop + 7 packets/minute max")
