import ipaddress
from typing import Dict, List


def analyze_cidr(cidr: str) -> Dict[str, object]:
    """Return network details for an IPv4 CIDR block."""
    network = ipaddress.IPv4Network(cidr, strict=False)
    hosts = list(network.hosts())
    first_host = str(hosts[0]) if hosts else str(network.network_address)
    last_host = str(hosts[-1]) if hosts else str(network.broadcast_address)

    return {
        "cidr": str(network),
        "network_address": str(network.network_address),
        "broadcast_address": str(network.broadcast_address),
        "netmask": str(network.netmask),
        "prefix_length": network.prefixlen,
        "usable_hosts": len(hosts),
        "first_host": first_host,
        "last_host": last_host,
    }


def allocate_vlsm(base_cidr: str, requirements: Dict[str, int]) -> List[Dict[str, object]]:
    """
    Allocate non-overlapping IPv4 subnets using VLSM.
    requirements: mapping of Wi-Fi zone / lab name -> required usable host count.
    """
    parent = ipaddress.IPv4Network(base_cidr, strict=False)
    sorted_reqs = sorted(requirements.items(), key=lambda item: item[1], reverse=True)

    current_ip = int(parent.network_address)
    parent_end = int(parent.broadcast_address)
    allocations: List[Dict[str, object]] = []

    for zone_name, host_count in sorted_reqs:
        if host_count <= 0:
            raise ValueError(f"Host count for {zone_name} must be positive.")

        needed_addresses = host_count + 2  # network + broadcast
        host_bits = 0
        while (1 << host_bits) < needed_addresses:
            host_bits += 1

        prefix = 32 - host_bits
        block_size = 1 << host_bits

        # Align current_ip to the block boundary
        if current_ip % block_size != 0:
            current_ip = ((current_ip // block_size) + 1) * block_size

        if current_ip + block_size - 1 > parent_end:
            raise ValueError(f"Not enough address space in {base_cidr} for {zone_name}.")

        subnet = ipaddress.IPv4Network((current_ip, prefix))
        info = analyze_cidr(str(subnet))
        info["zone"] = zone_name
        info["requested_hosts"] = host_count
        allocations.append(info)

        current_ip += block_size

    return allocations


def summarize_routes(cidrs: List[str]) -> List[str]:
    """Collapse contiguous or overlapping IPv4 CIDR blocks into summary routes."""
    networks = [ipaddress.IPv4Network(c, strict=False) for c in cidrs]
    collapsed = ipaddress.collapse_addresses(networks)
    return [str(net) for net in collapsed]