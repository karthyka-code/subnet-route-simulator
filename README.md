# subnet-route-simulator

An IPv4 subnet planner, VLSM allocator, CIDR route summarizer, and Dijkstra shortest-path simulator modeled around a multi-Wi-Fi campus topology (such as College of Engineering Chengannur Wi-Fi access points, switches, and core gateway).

## Features

- **CIDR Block Analysis (`src/subnetting.py`):** Computes network address, broadcast address, subnet mask, prefix length, usable host count, and usable IP range.
- **VLSM Allocation:** Allocates non-overlapping IPv4 subnets for Wi-Fi zones (`CEC-CSE-WiFi`, `CEC-AIML-WiFi`, `CEC-ECE-WiFi`, `CEC-EEE-WiFi`, `CEC-CAMPUS-COMMON`) based on host demand.
- **CIDR Route Summarization:** Aggregates contiguous IPv4 CIDR prefixes into concise summary blocks.
- **Dijkstra Shortest-Path Routing (`src/routing.py`):** Computes lowest-cost hop-by-hop routes across access points, department switches, and `R-CORE-GW` in `O((V + E) log V)` time, including dynamic link-cost updates for congestion/rerouting simulation.
- **CLI Interface (`src/cli.py`):** Supports `subnet`, `vlsm`, `summarize`, and `route` subcommands.

## Project Structure

```text
C:\Users\Admin\subnet-route-simulator\
├── src\
│   ├── __init__.py
│   ├── subnetting.py
│   ├── routing.py
│   └── cli.py
├── tests\
│   └── test_network.py
├── .gitignore
└── README.md