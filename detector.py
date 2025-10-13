# detector.py
from scapy.all import sniff, IP
from collections import defaultdict
import csv, time, os, threading

flows = defaultdict(lambda: {
    "last_ttl": None,
    "last_time": None,
    "suspect_count": 0
})

THRESHOLD_TTL_CHANGE = 2
TIME_WINDOW = 3.0
SUSPECT_LIMIT = 3
LOG_FILE = "data/loop_log.csv"
os.makedirs("data", exist_ok=True)

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "src", "dst", "ttl_change", "time_diff", "suspect"])

stop_sniffing = threading.Event()
sniffer_thread = None

def analyze_packet(pkt):
    if not pkt.haslayer(IP):
        return
    src, dst, ttl = pkt[IP].src, pkt[IP].dst, pkt[IP].ttl
    now = time.time()
    flow = flows[(src, dst)]

    if flow["last_ttl"] is not None:
        ttl_diff = abs(ttl - flow["last_ttl"])
        time_diff = now - flow["last_time"]
        suspect = False

        if ttl_diff >= THRESHOLD_TTL_CHANGE and time_diff < TIME_WINDOW:
            flow["suspect_count"] += 1
            suspect = True
            if flow["suspect_count"] >= SUSPECT_LIMIT:
                print(f"[!] Silent loop likely between {src} and {dst}")
                flow["suspect_count"] = 0

        with open(LOG_FILE, "a", newline="") as f:
            csv.writer(f).writerow([now, src, dst, ttl_diff, round(time_diff, 3), suspect])

    flow["last_ttl"] = ttl
    flow["last_time"] = now

def start_sniff(interface):
    print(f"[*] Sniffing started on {interface}...")
    sniff(iface=interface, prn=analyze_packet, store=False, stop_filter=lambda p: stop_sniffing.is_set())

def start_capture(interface):
    global sniffer_thread
    stop_sniffing.clear()
    sniffer_thread = threading.Thread(target=start_sniff, args=(interface,), daemon=True)
    sniffer_thread.start()

def stop_capture():
    print("[*] Stopping capture...")
    stop_sniffing.set()
