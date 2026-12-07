# Subnet Scout

A web-based IPv4 subnet calculator with a visual breakdown of network and host bits.

## Features

- Accepts an IPv4 address and CIDR prefix.
- Calculates the network address, subnet mask, wildcard mask, and broadcast address.
- Displays the first and last usable addresses, host count, and total address count.
- Handles `/31` point-to-point networks and `/32` host routes.
- Includes input validation, example networks, and a responsive interface.
- Provides a JSON calculation API and a health endpoint with build information.

## Endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /` | Calculator interface |
| `POST /` | Calculate a submitted subnet |
| `POST /api/calculate` | Calculate a JSON `cidr` value |
| `GET /healthz` | Application health and build version |

Built with Python, Flask, and Gunicorn.
