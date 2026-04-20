import socket
import json
import time

# Load config
with open("config.json") as f:
    config = json.load(f)

SERVER_IP = config["server_ip"]
PORT = config["port"]

SUBNET = config["network"]["subnet"]

LEASE_TIME = config["lease"]["time_seconds"]

IP_POOL = [
    f"{SUBNET}{i}"
    for i in range(config["ip_pool"]["start"], config["ip_pool"]["end"])
]

LEASES = {}

# Zero Trust MAC list
ALLOWED_DEVICES = set(config["security"]["allowed_devices"].keys())


def log(msg):
    print(f"[DHCP] {msg}")


def is_authorized(mac):
    return mac in ALLOWED_DEVICES


def assign_ip(mac):
    # reuse lease if still active
    if mac in LEASES:
        return LEASES[mac]["ip"]

    if not IP_POOL:
        return None

    ip = IP_POOL.pop(0)
    LEASES[mac] = {
        "ip": ip,
        "expiry": time.time() + LEASE_TIME
    }
    return ip


def cleanup_leases():
    now = time.time()
    expired = [m for m, lease in LEASES.items() if lease["expiry"] < now]

    for mac in expired:
        log(f"Lease expired for {mac}")
        IP_POOL.append(LEASES[mac]["ip"])
        del LEASES[mac]


# UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((SERVER_IP, PORT))

log(f"DHCP Server running on {SERVER_IP}:{PORT}")

while True:
    try:
        data, addr = sock.recvfrom(1024)

        try:
            request = json.loads(data.decode())
        except Exception:
            log("Invalid JSON received")
            continue

        mac = request.get("mac")
        msg_type = request.get("type")

        log(f"{msg_type} from {mac}")

        cleanup_leases()

        response = {}

        # Validation
        if not mac or not msg_type:
            response = {"type": "ERROR", "reason": "Missing fields"}

        elif not is_authorized(mac):
            response = {"type": "DENY", "reason": "Unauthorized device"}
            log(f"Blocked device: {mac}")

        elif msg_type == "DISCOVER":
            ip = assign_ip(mac)
            if ip:
                response = {
                    "type": "OFFER",
                    "ip": ip,
                    "gateway": config["network"]["default_gateway"],
                    "dns": config["network"]["dns_servers"],
                    "subnet": config["network"]["subnet_mask"]
                }
            else:
                response = {"type": "NAK", "reason": "No IPs available"}

        elif msg_type == "REQUEST":
            ip = LEASES.get(mac, {}).get("ip")
            if ip:
                response = {"type": "ACK", "ip": ip}
            else:
                response = {"type": "NAK", "reason": "Lease not found"}

        else:
            response = {"type": "ERROR", "reason": "Unknown request"}

        sock.sendto(json.dumps(response).encode(), addr)

    except Exception as e:
        log(f"Server crash handled: {e}")