import socket
import json

SERVER = ("127.0.0.1", 6767)
MAC = "AA:BB:CC:DD:EE:01"

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(5)


def send(msg):
    try:
        sock.sendto(json.dumps(msg).encode(), SERVER)
        data, _ = sock.recvfrom(1024)
        return json.loads(data.decode())
    except socket.timeout:
        print("No response from server")
        return None
    except Exception as e:
        print("Client error:", e)
        return None


# DISCOVER
offer = send({
    "type": "DISCOVER",
    "mac": MAC
})

print("\nOFFER:", offer)

if not offer or offer.get("type") != "OFFER":
    print("Failed to get OFFER")
    exit()

# REQUEST
ack = send({
    "type": "REQUEST",
    "mac": MAC
})

print("\nACK:", ack)