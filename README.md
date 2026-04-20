### Project: DHCP Server Simulator (Python + UDP + Zero Trust)


DHCP is a network protocol that automatically gives devices the network settings they need to connect to a network.

Instead of manually configuring:

IP address
Subnet mask
Gateway
DNS

DHCP does it automatically.


How DHCP works (step-by-step)

DHCP uses a 4-step process often called DORA:

1. 🔍 DISCOVER (Client → Network)

When a device joins a network:

👉 It has no IP yet, so it broadcasts:

“Is there a DHCP server here?”

It sends:

Source: 0.0.0.0
Destination: broadcast (everyone listens)
2. 📦 OFFER (Server → Client)

A DHCP server responds:

“I have an IP for you”

It offers:

IP address
Lease time
Network settings
3. 📩 REQUEST (Client → Server)

Client responds:

“I want that IP you offered me”

This confirms selection.

4. ✅ ACK (Server → Client)

Server confirms:

“OK, you now officially own this IP”

Now the device is fully connected to the network.

Recreating a simplified version of how DHCP works (like what you configure on Cisco routers), but in Python.

### We’ll break it into 3 layers:

1.DHCP Core Logic (UDP server)
2.Lease Management (IP assignment)
3.Zero Trust Security (MAC whitelist)

###
Real DHCP uses:

Discover → Offer → Request → Acknowledge (DORA)

We’ll simulate this flow using UDP messages:

Step	Client → Server	Meaning
1	DISCOVER	“I need an IP”
2	OFFER	“Here’s an IP”
3	REQUEST	“I accept that IP”
4	ACK	“Confirmed”



Start with a simple UDP listener:
We simulate a subnet:


### Server (server.py)
Waits for requests
Decides what IP to give
Keeps track of leases (state)
Controls the “network rules”

### Client (client.py)
Requests an IP address
Sends messages like:
DISCOVER
REQUEST
Waits for server response


### This is exactly how real networking systems behave:

Your laptop (client)
Router/DHCP server (server)
They don’t “stay connected”
They just exchange messages when needed

That’s how:

WiFi assigns your IP
Mobile networks assign addresses
Enterprise networks manage devices