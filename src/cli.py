import argparse
from typing import Dict, List

from src.routing import build_cec_wifi_topology
from src.subnetting import allocate_vlsm, analyze_cidr, summarize_routes

DEFAULT_WIFI_HOSTS: Dict[str, int] = {
    "CEC-CSE-WiFi": 220,
    "CEC-AIML-WiFi": 110,
    "CEC-ECE-WiFi": 110,
    "CEC-EEE-WiFi": 50,
    "CEC-CAMPUS-COMMON": 50,
}


def cmd_subnet(cidr: str) -> None:
    info = analyze_cidr(cidr)
    print(f"CIDR Block       : {info['cidr']}")
    print(f"Network Address  : {info['network_address']}")
    print(f"Broadcast Address: {info['broadcast_address']}")
    print(f"Subnet Mask      : {info['netmask']} (/{info['prefix_length']})")
    print(f"Usable Hosts     : {info['usable_hosts']}")
    print(f"Usable Range     : {info['first_host']} - {info['last_host']}")


def cmd_vlsm(base_cidr: str) -> None:
    allocations = allocate_vlsm(base_cidr, DEFAULT_WIFI_HOSTS)
    print(f"VLSM Allocation for CEC Wi-Fi Zones under {base_cidr}:\n")
    for item in allocations:
        print(
            f"- {item['zone']:<18} | Req: {item['requested_hosts']:>3} | "
            f"Subnet: {item['cidr']:<17} | Usable: {item['first_host']} - {item['last_host']}"
        )


def cmd_summarize(cidrs: List[str]) -> None:
    summary = summarize_routes(cidrs)
    print("Summarized CIDR Blocks:")
    for block in summary:
        print(f"- {block}")


def cmd_route(source: str, goal: str, congestion_link: str | None, new_cost: float | None) -> None:
    net = build_cec_wifi_topology()

    if congestion_link and new_cost is not None:
        parts = congestion_link.split("=", 1)
        if len(parts) != 2 or "-" not in parts[0]:
            raise ValueError("Use format --congestion AP-AIML-SW-AIML=15.0 or pass source/target cleanly.")
        nodes_part = parts[0]
        # Expect format SOURCE:TARGET=COST
        if ":" not in nodes_part:
            raise ValueError("Use format SOURCE:TARGET=COST, for example AP-AIML:SW-AIML=15.0")
        u, v = nodes_part.split(":", 1)
        net.update_link_cost(u.strip(), v.strip(), new_cost)
        print(f"Updated link {u.strip()} <-> {v.strip()} cost to {new_cost}\n")

    result = net.shortest_path(source, goal)
    if result is None:
        print(f"No route found from {source} to {goal}.")
        return

    total_cost, path = result
    print(f"Source      : {source}")
    print(f"Destination : {goal}")
    print(f"Total Cost  : {total_cost}")
    print(f"Hop Path    : {' -> '.join(path)}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CEC Multi-Wi-Fi IPv4 Subnet Planner and Dijkstra Route Simulator"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_subnet = subparsers.add_parser("subnet", help="Analyze a single IPv4 CIDR block")
    p_subnet.add_argument("cidr", help="Example: 10.24.0.0/24")

    p_vlsm = subparsers.add_parser("vlsm", help="Allocate subnets for CEC Wi-Fi zones")
    p_vlsm.add_argument("--base", default="10.24.0.0/21", help="Base IPv4 CIDR block")

    p_sum = subparsers.add_parser("summarize", help="Aggregate contiguous CIDR blocks")
    p_sum.add_argument("cidrs", nargs="+", help="Space-separated CIDR blocks")

    p_route = subparsers.add_parser("route", help="Find shortest path across CEC Wi-Fi topology")
    p_route.add_argument("--from", dest="source", required=True, help="Source node (e.g., AP-AIML)")
    p_route.add_argument("--to", dest="goal", required=True, help="Destination node (e.g., R-CORE-GW)")
    p_route.add_argument(
        "--link-cost",
        dest="congestion_link",
        default=None,
        help="Optional link in SOURCE:TARGET format to update cost",
    )
    p_route.add_argument(
        "--cost",
        dest="new_cost",
        type=float,
        default=None,
        help="New cost when --link-cost is provided",
    )

    args = parser.parse_args()

    if args.command == "subnet":
        cmd_subnet(args.cidr)
    elif args.command == "vlsm":
        cmd_vlsm(args.base)
    elif args.command == "summarize":
        cmd_summarize(args.cidrs)
    elif args.command == "route":
        cmd_route(args.source, args.goal, args.congestion_link, args.new_cost)


if __name__ == "__main__":
    main()