"""
Dependency Analyzer

Analyzes operator dependencies and builds dependency graphs.
"""

import networkx as nx
import logging
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)


class DependencyAnalyzer:
    """Analyzes operator dependencies"""

    def __init__(self, cluster_state):
        """
        Initialize analyzer with cluster state

        Args:
            cluster_state: ClusterState object with operators
        """
        self.cluster_state = cluster_state
        self.graph = nx.DiGraph()

    def build_graph(self) -> nx.DiGraph:
        """
        Build dependency graph from operators

        Returns:
            NetworkX directed graph
        """
        logger.info(f"Building dependency graph for {len(self.cluster_state.operators)} operators")

        # Add nodes for each operator
        for operator in self.cluster_state.operators:
            self.graph.add_node(
                operator.name,
                version=operator.version,
                namespace=operator.namespace,
                phase=operator.phase,
                owned_crds=operator.owned_crds,
                required_crds=operator.required_crds
            )

        # Add edges for dependencies
        for operator in self.cluster_state.operators:
            for dep in operator.dependencies:
                # Find the operator that provides this dependency
                target_op = self._find_operator_by_name(dep.name)
                if target_op:
                    self.graph.add_edge(
                        operator.name,
                        target_op.name,
                        type=dep.type,
                        version=dep.version
                    )

            # Add edges based on CRD requirements
            for required_crd in operator.required_crds:
                owner_op = self._find_crd_owner(required_crd)
                if owner_op and owner_op.name != operator.name:
                    self.graph.add_edge(
                        operator.name,
                        owner_op.name,
                        type="required",
                        reason=f"requires CRD: {required_crd}"
                    )

        logger.info(f"Graph built: {self.graph.number_of_nodes()} nodes, {self.graph.number_of_edges()} edges")
        return self.graph

    def _find_operator_by_name(self, name: str):
        """Find operator by package name"""
        for op in self.cluster_state.operators:
            # Match by display name or CSV name
            if name.lower() in op.name.lower() or name.lower() in op.csv_name.lower():
                return op
        return None

    def _find_crd_owner(self, crd_name: str):
        """Find operator that owns a CRD"""
        for op in self.cluster_state.operators:
            if crd_name in op.owned_crds:
                return op
        return None

    def detect_circular_dependencies(self) -> List[List[str]]:
        """
        Detect circular dependencies in the graph

        Returns:
            List of cycles (each cycle is a list of operator names)
        """
        try:
            cycles = list(nx.simple_cycles(self.graph))
            if cycles:
                logger.warning(f"Found {len(cycles)} circular dependencies")
            return cycles
        except Exception as e:
            logger.error(f"Error detecting cycles: {e}")
            return []

    def find_missing_dependencies(self) -> List[Dict]:
        """
        Find operators with missing dependencies

        Returns:
            List of missing dependency info
        """
        missing = []

        for operator in self.cluster_state.operators:
            for dep in operator.dependencies:
                target_op = self._find_operator_by_name(dep.name)
                if not target_op:
                    missing.append({
                        "operator": operator.name,
                        "missing_dependency": dep.name,
                        "type": dep.type,
                        "version": dep.version
                    })

            for required_crd in operator.required_crds:
                owner_op = self._find_crd_owner(required_crd)
                if not owner_op:
                    missing.append({
                        "operator": operator.name,
                        "missing_crd": required_crd,
                        "type": "required"
                    })

        if missing:
            logger.warning(f"Found {len(missing)} missing dependencies")

        return missing

    def get_dependency_depth(self, operator_name: str) -> int:
        """
        Calculate dependency depth for an operator

        Args:
            operator_name: Operator name

        Returns:
            Depth (number of levels of dependencies)
        """
        if operator_name not in self.graph:
            return 0

        try:
            # Find longest path from this node
            depths = nx.single_source_shortest_path_length(self.graph, operator_name)
            return max(depths.values()) if depths else 0
        except Exception as e:
            logger.error(f"Error calculating depth for {operator_name}: {e}")
            return 0

    def get_dependents(self, operator_name: str) -> List[str]:
        """
        Get operators that depend on this operator

        Args:
            operator_name: Operator name

        Returns:
            List of operator names that depend on this operator
        """
        if operator_name not in self.graph:
            return []

        return list(self.graph.predecessors(operator_name))

    def get_dependencies(self, operator_name: str) -> List[str]:
        """
        Get operators that this operator depends on

        Args:
            operator_name: Operator name

        Returns:
            List of operator names this operator depends on
        """
        if operator_name not in self.graph:
            return []

        return list(self.graph.successors(operator_name))

    def to_json(self) -> Dict:
        """
        Convert graph to JSON format for frontend

        Returns:
            Dictionary with nodes and edges
        """
        nodes = []
        edges = []

        for node in self.graph.nodes(data=True):
            node_name = node[0]
            node_data = node[1]

            nodes.append({
                "id": node_name,
                "label": node_name,
                "version": node_data.get("version", "Unknown"),
                "namespace": node_data.get("namespace", "Unknown"),
                "phase": node_data.get("phase", "Unknown"),
                "dependents_count": len(self.get_dependents(node_name)),
                "dependencies_count": len(self.get_dependencies(node_name))
            })

        for edge in self.graph.edges(data=True):
            source = edge[0]
            target = edge[1]
            edge_data = edge[2]

            edges.append({
                "source": source,
                "target": target,
                "type": edge_data.get("type", "required"),
                "reason": edge_data.get("reason", "dependency")
            })

        return {
            "nodes": nodes,
            "edges": edges,
            "stats": {
                "total_operators": len(nodes),
                "total_dependencies": len(edges),
                "circular_dependencies": len(self.detect_circular_dependencies()),
                "missing_dependencies": len(self.find_missing_dependencies())
            }
        }


def build_dependency_graph(cluster_state) -> Dict:
    """
    Convenience function to build dependency graph

    Args:
        cluster_state: ClusterState object

    Returns:
        Dictionary with graph data
    """
    analyzer = DependencyAnalyzer(cluster_state)
    analyzer.build_graph()
    return analyzer.to_json()


# Test functionality
if __name__ == "__main__":
    import sys
    import os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

    from parsers.mustgather_parser import parse_mustgather

    if len(sys.argv) < 2:
        print("Usage: python dependency_analyzer.py <path-to-must-gather.tar.gz>")
        sys.exit(1)

    archive_path = sys.argv[1]

    print(f"Parsing must-gather: {archive_path}")
    cluster_state = parse_mustgather(archive_path)

    print(f"Building dependency graph...")
    analyzer = DependencyAnalyzer(cluster_state)
    graph = analyzer.build_graph()

    print(f"\n{'='*60}")
    print(f"DEPENDENCY GRAPH")
    print(f"{'='*60}\n")

    print(f"Operators: {graph.number_of_nodes()}")
    print(f"Dependencies: {graph.number_of_edges()}\n")

    # Check for circular dependencies
    cycles = analyzer.detect_circular_dependencies()
    if cycles:
        print(f"⚠️  CIRCULAR DEPENDENCIES FOUND: {len(cycles)}")
        for cycle in cycles:
            print(f"  - {' → '.join(cycle)} → {cycle[0]}")
        print()

    # Check for missing dependencies
    missing = analyzer.find_missing_dependencies()
    if missing:
        print(f"⚠️  MISSING DEPENDENCIES: {len(missing)}")
        for m in missing[:5]:  # Show first 5
            if 'missing_dependency' in m:
                print(f"  - {m['operator']} requires {m['missing_dependency']} ({m['type']})")
            elif 'missing_crd' in m:
                print(f"  - {m['operator']} requires CRD {m['missing_crd']}")
        print()

    # Show operator dependencies
    print("Operator Dependencies:\n")
    for operator in cluster_state.operators[:5]:  # Show first 5
        deps = analyzer.get_dependencies(operator.name)
        dependents = analyzer.get_dependents(operator.name)

        print(f"{operator.name}:")
        if deps:
            print(f"  Depends on: {', '.join(deps)}")
        if dependents:
            print(f"  Used by: {', '.join(dependents)}")
        if not deps and not dependents:
            print(f"  (No dependencies)")
        print()
