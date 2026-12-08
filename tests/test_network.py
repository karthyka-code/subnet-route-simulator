import pytest

from src.routing import CampusNetworkGraph, build_cec_wifi_topology
from src.subnetting import allocate_vlsm, analyze_cidr, summarize_routes


def test_analyze_cidr_slash_24():
    info = analyze_cidr("10.24.0.0/24")
    assert info["network_address"] == "10.24.0.0"
    assert info["broadcast_address"] == "10.24.0.255"
    assert info["usable_hosts"] == 254
    assert info["first_host"] == "10.24.0.1"
    assert info["last_host"] == "10.24.0.254"


def test_allocate_vlsm_non_overlapping():
    reqs = {
        "CEC-CSE-WiFi": 220,
        "CEC-AIML-WiFi": 110,
        "CEC-ECE-WiFi": 50,
    }
    allocs = allocate_vlsm("10.24.0.0/21", reqs)
    assert len(allocs) == 3
    assert allocs[0]["zone"] == "CEC-CSE-WiFi"
    assert allocs[0]["usable_hosts"] >= 220
    assert allocs[1]["zone"] == "CEC-AIML-WiFi"
    assert allocs[1]["usable_hosts"] >= 110
    assert allocs[2]["zone"] == "CEC-ECE-WiFi"
    assert allocs[2]["usable_hosts"] >= 50


def test_allocate_vlsm_raises_when_space_insufficient():
    with pytest.raises(ValueError):
        allocate_vlsm("10.24.0.0/28", {"CEC-CSE-WiFi": 50})


def test_summarize_routes():
    summary = summarize_routes(["10.24.0.0/25", "10.24.0.128/25"])
    assert summary == ["10.24.0.0/24"]


def test_dijkstra_shortest_path_and_reroute():
    net = build_cec_wifi_topology()
    result = net.shortest_path("AP-AIML", "R-CORE-GW")
    assert result is not None
    cost, path = result
    assert path[0] == "AP-AIML"
    assert path[-1] == "R-CORE-GW"
    assert cost == pytest.approx(6.0)

    # Simulate heavy congestion on AP-AIML <-> SW-AIML
    net.update_link_cost("AP-AIML", "SW-AIML", 50.0)
    assert net.shortest_path("AP-AIML", "SW-AIML") == (50.0, ["AP-AIML", "SW-AIML"])


def test_disconnected_graph_returns_none():
    g = CampusNetworkGraph()
    g.add_link("A", "B", 1.0)
    g.add_node("ISOLATED")
    assert g.shortest_path("A", "ISOLATED") is None