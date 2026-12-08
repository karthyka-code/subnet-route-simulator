import heapq
from typing import Dict, List, Optional, Tuple


class CampusNetworkGraph:
    """Weighted undirected or directed graph modeling CEC Wi-Fi APs, switches, and core gateway."""

    def __init__(self, directed: bool = False) -> None:
        self.directed = directed
        self.adjacency: Dict[str, List[Tuple[str, float]]] = {}

    def add_node(self, node: str) -> None:
        if node not in self.adjacency:
            self.adjacency[node] = []

    def add_link(self, source: str, target: str, cost: float) -> None:
        if cost < 0:
            raise ValueError("Link cost cannot be negative.")
        self.add_node(source)
        self.add_node(target)
        self.adjacency[source].append((target, cost))
        if not self.directed:
            self.adjacency[target].append((source, cost))

    def update_link_cost(self, source: str, target: str, new_cost: float) -> None:
        """Update link cost to simulate congestion or link degradation."""
        if new_cost < 0:
            raise ValueError("Link cost cannot be negative.")
        if source not in self.adjacency or target not in self.adjacency:
            raise KeyError("Both nodes must exist in the network graph.")

        self._replace_edge_cost(source, target, new_cost)
        if not self.directed:
            self._replace_edge_cost(target, source, new_cost)

    def _replace_edge_cost(self, u: str, v: str, new_cost: float) -> None:
        updated: List[Tuple[str, float]] = []
        found = False
        for neighbor, weight in self.adjacency[u]:
            if neighbor == v and not found:
                updated.append((v, new_cost))
                found = True
            else:
                updated.append((neighbor, weight))
        if not found:
            updated.append((v, new_cost))
        self.adjacency[u] = updated

    def shortest_path(self, start: str, goal: str) -> Optional[Tuple[float, List[str]]]:
        """Compute lowest-cost path using Dijkstra's algorithm: O((V + E) log V)."""
        if start not in self.adjacency or goal not in self.adjacency:
            return None

        distances: Dict[str, float] = {node: float("inf") for node in self.adjacency}
        previous: Dict[str, Optional[str]] = {node: None for node in self.adjacency}
        distances[start] = 0.0

        pq: List[Tuple[float, str]] = [(0.0, start)]

        while pq:
            current_cost, current_node = heapq.heappop(pq)

            if current_cost > distances[current_node]:
                continue

            if current_node == goal:
                break

            for neighbor, weight in self.adjacency[current_node]:
                new_cost = current_cost + weight
                if new_cost < distances[neighbor]:
                    distances[neighbor] = new_cost
                    previous[neighbor] = current_node
                    heapq.heappush(pq, (new_cost, neighbor))

        if distances[goal] == float("inf"):
            return None

        path: List[str] = []
        curr: Optional[str] = goal
        while curr is not None:
            path.append(curr)
            curr = previous[curr]
        path.reverse()

        return distances[goal], path


def build_cec_wifi_topology() -> CampusNetworkGraph:
    """
    Build a sample CEC multi-Wi-Fi topology:
    AP-CSE, AP-AIML, AP-ECE, AP-EEE -> Dept Switches -> R-CORE-GW
    """
    net = CampusNetworkGraph(directed=False)

    # Access points to department distribution switches
    net.add_link("AP-CSE", "SW-CSE", 1.5)
    net.add_link("AP-AIML", "SW-AIML", 2.0)
    net.add_link("AP-ECE", "SW-ECE", 2.0)
    net.add_link("AP-EEE", "SW-EEE", 2.5)

    # Department switches to central campus core gateway
    net.add_link("SW-CSE", "R-CORE-GW", 3.0)
    net.add_link("SW-AIML", "R-CORE-GW", 4.0)
    net.add_link("SW-ECE", "R-CORE-GW", 3.5)
    net.add_link("SW-EEE", "R-CORE-GW", 4.0)

    # Inter-department / backup links
    net.add_link("SW-CSE", "SW-AIML", 2.5)
    net.add_link("SW-ECE", "SW-EEE", 2.0)
    net.add_link("SW-AIML", "SW-ECE", 5.0)

    return net