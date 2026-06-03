"""
Must-gather Parser

Extracts operator information from OpenShift must-gather archives.
"""

import os
import tarfile
import yaml
import logging
from pathlib import Path
from typing import List, Dict, Optional
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.models.operator import Operator, Dependency, ClusterState

logger = logging.getLogger(__name__)


class MustGatherParser:
    """Parser for OpenShift must-gather archives"""

    def __init__(self, archive_path: str):
        """
        Initialize parser with must-gather archive path

        Args:
            archive_path: Path to must-gather .tar.gz file
        """
        self.archive_path = archive_path
        self.extract_dir = None
        self.operators = []
        self.ocp_version = "Unknown"

    def parse(self) -> ClusterState:
        """
        Parse must-gather and extract operator data

        Returns:
            ClusterState with all extracted operators
        """
        logger.info(f"Parsing must-gather: {self.archive_path}")

        try:
            # Extract archive
            self.extract_dir = self._extract_archive()

            # Extract OCP version
            self.ocp_version = self._extract_ocp_version()

            # Find and parse operator CSVs
            self.operators = self._parse_operators()

            logger.info(f"Successfully parsed {len(self.operators)} operators")

            # Create cluster state
            cluster_state = ClusterState(
                ocp_version=self.ocp_version,
                operators=self.operators,
                upload_id=os.path.basename(self.archive_path)
            )

            return cluster_state

        except Exception as e:
            logger.error(f"Error parsing must-gather: {e}")
            raise

    def _extract_archive(self) -> str:
        """
        Extract must-gather archive to temporary directory

        Returns:
            Path to extracted directory
        """
        logger.info("Extracting archive...")

        # Create extraction directory
        extract_dir = self.archive_path.replace('.tar.gz', '').replace('.tar', '')
        extract_dir = f"{extract_dir}_extracted"

        if os.path.exists(extract_dir):
            logger.info(f"Using existing extraction: {extract_dir}")
            return extract_dir

        os.makedirs(extract_dir, exist_ok=True)

        # Extract archive
        with tarfile.open(self.archive_path, 'r:gz') as tar:
            tar.extractall(path=extract_dir)

        logger.info(f"Extracted to: {extract_dir}")
        return extract_dir

    def _extract_ocp_version(self) -> str:
        """
        Extract OpenShift version from must-gather

        Returns:
            OCP version string
        """
        # Look for clusterversion.yaml
        for root, dirs, files in os.walk(self.extract_dir):
            if 'clusterversion' in root.lower():
                for file in files:
                    if file.endswith('.yaml'):
                        filepath = os.path.join(root, file)
                        try:
                            with open(filepath, 'r') as f:
                                data = yaml.safe_load(f)
                                if data and 'status' in data:
                                    if 'desired' in data['status']:
                                        version = data['status']['desired'].get('version', 'Unknown')
                                        logger.info(f"Found OCP version: {version}")
                                        return version
                        except Exception as e:
                            logger.warning(f"Could not parse {filepath}: {e}")
                            continue

        logger.warning("Could not find OCP version, using 'Unknown'")
        return "Unknown"

    def _parse_operators(self) -> List[Operator]:
        """
        Parse all operators from must-gather (deduplicated)

        Returns:
            List of Operator objects (deduplicated by name+version)
        """
        operators = []
        seen_operators = {}  # Track unique operators by name+version

        # Look for operator CSVs in common locations
        csv_paths = self._find_csv_files()

        logger.info(f"Found {len(csv_paths)} CSV files")

        for csv_path in csv_paths:
            try:
                operator = self._parse_csv_file(csv_path)
                if operator:
                    # Create unique key: name + version
                    unique_key = f"{operator.name}:{operator.version}"

                    # Only keep first occurrence (prefer openshift-operators namespace)
                    if unique_key not in seen_operators:
                        seen_operators[unique_key] = operator
                        operators.append(operator)
                    elif 'openshift-operators' in csv_path and operator.namespace == 'openshift-operators':
                        # Replace with openshift-operators version if found
                        seen_operators[unique_key] = operator
                        # Remove old one and add new
                        operators = [op for op in operators if f"{op.name}:{op.version}" != unique_key]
                        operators.append(operator)
                    else:
                        # Skip duplicate
                        logger.debug(f"Skipping duplicate operator: {unique_key} in namespace {operator.namespace}")
            except Exception as e:
                logger.warning(f"Error parsing {csv_path}: {e}")
                continue

        logger.info(f"Parsed {len(operators)} unique operators (deduplicated from {len(csv_paths)} CSV files)")
        return operators

    def _find_csv_files(self) -> List[str]:
        """
        Find all ClusterServiceVersion YAML files

        Returns:
            List of file paths
        """
        csv_files = []

        # Common paths for operator CSVs
        search_patterns = [
            'cluster-scoped-resources/operators.coreos.com/clusterserviceversions',
            'namespaces/*/operators.coreos.com/clusterserviceversions',
        ]

        for root, dirs, files in os.walk(self.extract_dir):
            for file in files:
                if file.endswith('.yaml'):
                    # Check if this looks like a CSV file
                    filepath = os.path.join(root, file)
                    if 'clusterserviceversion' in root.lower() or 'csv' in root.lower():
                        csv_files.append(filepath)

        return csv_files

    def _parse_csv_file(self, filepath: str) -> Optional[Operator]:
        """
        Parse a ClusterServiceVersion YAML file

        Args:
            filepath: Path to CSV file

        Returns:
            Operator object or None
        """
        try:
            with open(filepath, 'r') as f:
                data = yaml.safe_load(f)

            if not data:
                return None

            # Extract basic info
            metadata = data.get('metadata', {})
            spec = data.get('spec', {})
            status = data.get('status', {})

            name = spec.get('displayName') or metadata.get('name', 'Unknown')
            version = spec.get('version', 'Unknown')
            namespace = metadata.get('namespace', 'Unknown')
            csv_name = metadata.get('name', 'Unknown')

            # Extract phase/status
            phase = status.get('phase', 'Unknown')

            # Extract dependencies
            dependencies = self._parse_dependencies(spec)

            # Extract owned CRDs
            owned_crds = [
                crd.get('name', '')
                for crd in spec.get('customresourcedefinitions', {}).get('owned', [])
            ]

            # Extract required CRDs
            required_crds = [
                crd.get('name', '')
                for crd in spec.get('customresourcedefinitions', {}).get('required', [])
            ]

            # Extract API services
            api_services = [
                api.get('name', '')
                for api in spec.get('apiservicedefinitions', {}).get('owned', [])
            ]

            # Create operator object
            operator = Operator(
                name=name,
                version=version,
                namespace=namespace,
                phase=phase,
                csv_name=csv_name,
                dependencies=dependencies,
                owned_crds=owned_crds,
                required_crds=required_crds,
                api_services=api_services,
                created_at=metadata.get('creationTimestamp')
            )

            return operator

        except Exception as e:
            logger.error(f"Error parsing CSV file {filepath}: {e}")
            return None

    def _parse_dependencies(self, spec: dict) -> List[Dependency]:
        """
        Parse operator dependencies from CSV spec

        Args:
            spec: CSV spec section

        Returns:
            List of Dependency objects
        """
        dependencies = []

        # Parse install modes and dependencies
        install = spec.get('install', {})
        if install and 'spec' in install:
            install_spec = install['spec']
            if 'clusterPermissions' in install_spec or 'permissions' in install_spec:
                # Operator has dependencies defined in install section
                pass

        # Parse required dependencies
        for dep in spec.get('dependencies', []):
            dep_type = dep.get('type', 'required')
            dep_name = dep.get('packageName', '')
            dep_version = dep.get('version', '')

            if dep_name:
                dependencies.append(Dependency(
                    type=dep_type,
                    name=dep_name,
                    version=dep_version
                ))

        return dependencies


def parse_mustgather(archive_path: str) -> ClusterState:
    """
    Convenience function to parse must-gather

    Args:
        archive_path: Path to must-gather archive

    Returns:
        ClusterState with extracted data
    """
    parser = MustGatherParser(archive_path)
    return parser.parse()


# Test functionality
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python mustgather_parser.py <path-to-must-gather.tar.gz>")
        sys.exit(1)

    archive_path = sys.argv[1]

    print(f"Parsing must-gather: {archive_path}")
    cluster_state = parse_mustgather(archive_path)

    print(f"\nOCP Version: {cluster_state.ocp_version}")
    print(f"Operators found: {len(cluster_state.operators)}")
    print(f"Healthy: {cluster_state.to_dict()['stats']['healthy']}")
    print(f"Degraded: {cluster_state.to_dict()['stats']['degraded']}")

    print("\nOperators:")
    for op in cluster_state.operators[:10]:  # Show first 10
        print(f"  - {op.name} ({op.version}) - {op.phase}")
