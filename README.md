# Usage
    python3 throttle.py 10.1.0.204/32
# To remove the rules later:
    bash
    iptables -D INPUT  -s 10.1.0.204/32 -m statistic --mode random --probability 0.99 -j DROP
    iptables -D FORWARD -s 10.1.0.204/32 -m statistic --mode random --probability 0.99 -j DROP
# Notes
    Requires root (run with sudo or as root on OpenWRT).