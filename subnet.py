"""IPv4 subnet calculations without enumerating large address ranges."""

from ipaddress import IPv4Interface


def calculate_subnet(cidr: str) -> dict:
    """Return conventional IPv4 subnet information, including /31 and /32."""
    if not isinstance(cidr, str):
        raise ValueError("Enter an IPv4 address with a prefix, like 192.168.1.42/24.")
    cidr = cidr.strip()
    if not cidr or len(cidr) > 64 or cidr.count("/") != 1:
        raise ValueError("Enter an IPv4 address with a prefix, like 192.168.1.42/24.")
    _, prefix_text = cidr.split("/")
    if not prefix_text.isascii() or not prefix_text.isdigit():
        raise ValueError("The prefix must be a whole number from 0 to 32.")
    prefix = int(prefix_text)
    if not 0 <= prefix <= 32:
        raise ValueError("The prefix must be a whole number from 0 to 32.")
    try:
        interface = IPv4Interface(cidr)
    except ValueError as exc:
        raise ValueError("That IPv4 address is invalid. Try 192.168.1.42/24.") from exc

    network = interface.network
    if prefix == 32:
        first = last = network.network_address
        usable = 1
        note = "A /32 identifies one address. Its usable range contains that single address."
    elif prefix == 31:
        first, last = network.network_address, network.broadcast_address
        usable = 2
        note = "For a /31 point-to-point link, both addresses are usable (RFC 3021)."
    else:
        first, last = network.network_address + 1, network.broadcast_address - 1
        usable = network.num_addresses - 2
        note = "The conventional host count excludes the network and broadcast addresses."

    bits = f"{int(interface.ip):032b}"
    return {
        "input_address": str(interface.ip),
        "cidr": str(network),
        "network_address": str(network.network_address),
        "prefix_length": prefix,
        "netmask": str(network.netmask),
        "wildcard_mask": str(network.hostmask),
        "broadcast_address": str(network.broadcast_address) if prefix < 31 else None,
        "first_host": str(first),
        "last_host": str(last),
        "usable_hosts": usable,
        "total_addresses": network.num_addresses,
        "network_bits": prefix,
        "host_bits": 32 - prefix,
        "binary_octets": [
            [{"value": bits[i], "network": i < prefix} for i in range(start, start + 8)]
            for start in range(0, 32, 8)
        ],
        "note": note,
    }
