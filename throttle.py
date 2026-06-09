#!/usr/bin/env python3
# www.github.com/greenfan
# www.russelldwyer.com
# openwrt client network bandwidth throttle and connection timeout utility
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