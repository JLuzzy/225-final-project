"""Check real subnet boundaries, invalid input, and large/small prefixes."""

import pytest

from subnet import calculate_subnet


@pytest.mark.parametrize(
    ("cidr", "network", "first", "last", "broadcast", "count"),
    [
        ("192.168.1.42/24", "192.168.1.0/24", "192.168.1.1", "192.168.1.254", "192.168.1.255", 254),
        ("10.20.30.45/27", "10.20.30.32/27", "10.20.30.33", "10.20.30.62", "10.20.30.63", 30),
        ("192.0.2.6/30", "192.0.2.4/30", "192.0.2.5", "192.0.2.6", "192.0.2.7", 2),
        ("192.0.2.10/31", "192.0.2.10/31", "192.0.2.10", "192.0.2.11", None, 2),
        ("10.0.0.5/32", "10.0.0.5/32", "10.0.0.5", "10.0.0.5", None, 1),
        ("0.0.0.0/0", "0.0.0.0/0", "0.0.0.1", "255.255.255.254", "255.255.255.255", 4294967294),
        ("255.255.255.255/32", "255.255.255.255/32", "255.255.255.255", "255.255.255.255", None, 1),
    ],
)
def test_expected_ranges(cidr, network, first, last, broadcast, count):
    result = calculate_subnet(cidr)
    assert result["cidr"] == network
    assert result["first_host"] == first
    assert result["last_host"] == last
    assert result["broadcast_address"] == broadcast
    assert result["usable_hosts"] == count


def test_masks_and_binary_split():
    result = calculate_subnet("192.168.1.42/24")
    assert result["netmask"] == "255.255.255.0"
    assert result["wildcard_mask"] == "0.0.0.255"
    assert result["total_addresses"] == 256
    bits = [bit for octet in result["binary_octets"] for bit in octet]
    assert "".join(bit["value"] for bit in bits) == "11000000101010000000000100101010"
    assert sum(bit["network"] for bit in bits) == 24


def test_trims_surrounding_whitespace():
    assert calculate_subnet("  192.168.1.42/24  ")["cidr"] == "192.168.1.0/24"


@pytest.mark.parametrize(
    "invalid",
    [
        "", "192.168.1.1", "192.168.1.1/24/2", "999.1.1.1/24", "192.168.1.1/-1",
        "192.168.1.1/33", "192.168.1.1/banana", "192.168.1.1/255.255.255.0",
        "192.168.1.1/２４", "::1/128", "192.168.001.1/24", "x" * 65,
        "example.com/24", "<script>alert(1)</script>", None, 123,
    ],
)
def test_invalid_inputs_raise_clear_error(invalid):
    with pytest.raises(ValueError):
        calculate_subnet(invalid)
