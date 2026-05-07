"""
Problem Detector

Analyzes operator data and detects issues.
"""

import json
import os
import logging
from typing import List, Dict
from packaging import version

logger = logging.getLogger(__name__)

# Load reference data
REFERENCE_DATA_DIR = os.path.join(os.path.dirname(__file__), '../../../data/reference-data')


class Problem:
    """Represents a detected problem"""

    def __init__(self, severity: str, title: str, description: str,
                 operator: str = None, impact: str = None,
                 resolution: str = None, kcs_link: str = None):
        self.severity = severity  # critical, warning, info
        self.title = title
        self.description = description
        self.operator = operator
        self.impact = impact
        self.resolution = resolution
        self.kcs_link = kcs_link

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "severity": self.severity,
            "title": self.title,
            "description": self.description,
            "operator": self.operator,
            "impact": self.impact,
            "resolution": self.resolution,
            "kcs_link": self.kcs_link
        }


class ProblemDetector:
    """Detects problems in operator configurations"""

    def __init__(self):
        """Initialize problem detector"""
        self.compatibility_matrix = self._load_compatibility_matrix()
        self.known_issues = self._load_known_issues()

    def _load_compatibility_matrix(self) -> dict:
        """Load OCP/operator compatibility matrix"""
        try:
            matrix_file = os.path.join(REFERENCE_DATA_DIR, 'compatibility_matrix.json')
            with open(matrix_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load compatibility matrix: {e}")
            return {"ocp_versions": {}}

    def _load_known_issues(self) -> dict:
        """Load known issues database"""
        try:
            issues_file = os.path.join(REFERENCE_DATA_DIR, 'known_issues.json')
            with open(issues_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load known issues: {e}")
            return {"issues": [], "configurations": []}

    def detect_problems(self, cluster_state, target_ocp_version: str = None) -> List[Problem]:
        """
        Detect all problems in cluster

        Args:
            cluster_state: ClusterState object with operators
            target_ocp_version: Target OCP version for upgrade (optional)

        Returns:
            List of Problem objects
        """
        problems = []

        # Use current OCP version if no target specified
        if not target_ocp_version:
            target_ocp_version = cluster_state.ocp_version

        logger.info(f"Detecting problems for OCP {target_ocp_version}")

        for operator in cluster_state.operators:
            # Check operator health
            problems.extend(self._check_operator_health(operator))

            # Check version compatibility
            problems.extend(self._check_version_compatibility(
                operator, target_ocp_version
            ))

            # Check known issues
            problems.extend(self._check_known_issues(operator))

        logger.info(f"Detected {len(problems)} problems")
        return problems

    def _check_operator_health(self, operator) -> List[Problem]:
        """Check if operator is healthy"""
        problems = []

        if operator.phase == "Failed":
            problems.append(Problem(
                severity="critical",
                title=f"{operator.name} is in Failed state",
                description=f"Operator {operator.name} (v{operator.version}) has failed",
                operator=operator.name,
                impact="Operator functionality unavailable, dependent services may be affected",
                resolution="Check operator logs with: oc logs -n {namespace} deployment/{operator-name}. "
                          "Verify resource requirements and dependencies are met."
            ))

        elif operator.phase == "Degraded":
            problems.append(Problem(
                severity="warning",
                title=f"{operator.name} is degraded",
                description=f"Operator {operator.name} (v{operator.version}) is not fully operational",
                operator=operator.name,
                impact="Some operator features may not work correctly",
                resolution="Check operator status and events for details"
            ))

        elif operator.phase == "Pending":
            problems.append(Problem(
                severity="info",
                title=f"{operator.name} is pending",
                description=f"Operator {operator.name} is still installing or updating",
                operator=operator.name,
                impact="Operator not yet ready",
                resolution="Wait for installation to complete, or check for errors"
            ))

        return problems

    def _check_version_compatibility(self, operator, ocp_version: str) -> List[Problem]:
        """Check operator version compatibility with OCP version"""
        problems = []

        # Extract major.minor from OCP version (e.g., "4.16.2" -> "4.16")
        ocp_major_minor = '.'.join(ocp_version.split('.')[:2])

        # Get compatibility info
        compat_info = self.compatibility_matrix.get("ocp_versions", {}).get(ocp_major_minor, {})
        if not compat_info:
            # No compatibility data for this OCP version
            return problems

        operator_compat = compat_info.get("operators", {}).get(operator.name)
        if not operator_compat:
            # No compatibility data for this operator
            return problems

        try:
            current_version = version.parse(operator.version)
            min_version_str = operator_compat.get("min_version")
            recommended_version_str = operator_compat.get("recommended")

            if min_version_str:
                min_version = version.parse(min_version_str)

                if current_version < min_version:
                    problems.append(Problem(
                        severity="critical",
                        title=f"{operator.name} incompatible with OCP {ocp_version}",
                        description=f"Operator version {operator.version} is not compatible with "
                                   f"OpenShift {ocp_version}. Minimum required: {min_version_str}",
                        operator=operator.name,
                        impact=f"Upgrade to OCP {ocp_version} will fail or operator will malfunction",
                        resolution=f"Upgrade {operator.name} to version {recommended_version_str} or later "
                                  f"before upgrading OpenShift"
                    ))

        except Exception as e:
            logger.warning(f"Error comparing versions for {operator.name}: {e}")

        return problems

    def _check_known_issues(self, operator) -> List[Problem]:
        """Check for known issues with this operator"""
        problems = []

        for issue in self.known_issues.get("issues", []):
            # Check if issue applies to this operator
            if issue.get("operator") != operator.name:
                continue

            # Check version match (if specified)
            issue_version = issue.get("version")
            if issue_version and issue_version != "*":
                if operator.version != issue_version:
                    continue

            # Check phase match (if specified)
            issue_phase = issue.get("phase")
            if issue_phase and operator.phase != issue_phase:
                continue

            # Issue applies - create problem
            problems.append(Problem(
                severity=issue.get("severity", "warning"),
                title=issue.get("title", "Known issue"),
                description=issue.get("description", ""),
                operator=operator.name,
                impact=issue.get("impact"),
                resolution=issue.get("resolution"),
                kcs_link=issue.get("kcs_link")
            ))

        return problems


def detect_problems(cluster_state, target_ocp_version: str = None) -> List[Problem]:
    """
    Convenience function to detect problems

    Args:
        cluster_state: ClusterState object
        target_ocp_version: Target OCP version (optional)

    Returns:
        List of Problem objects
    """
    detector = ProblemDetector()
    return detector.detect_problems(cluster_state, target_ocp_version)


# Test functionality
if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

    from parsers.mustgather_parser import parse_mustgather

    if len(sys.argv) < 2:
        print("Usage: python problem_detector.py <path-to-must-gather.tar.gz> [target-ocp-version]")
        sys.exit(1)

    archive_path = sys.argv[1]
    target_version = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Parsing must-gather: {archive_path}")
    cluster_state = parse_mustgather(archive_path)

    print(f"Detecting problems (target OCP: {target_version or cluster_state.ocp_version})...")
    problems = detect_problems(cluster_state, target_version)

    print(f"\n{'='*60}")
    print(f"PROBLEMS DETECTED: {len(problems)}")
    print(f"{'='*60}\n")

    # Group by severity
    critical = [p for p in problems if p.severity == "critical"]
    warnings = [p for p in problems if p.severity == "warning"]
    info = [p for p in problems if p.severity == "info"]

    if critical:
        print(f"🔴 CRITICAL ({len(critical)}):")
        for p in critical:
            print(f"  ❌ {p.title}")
            print(f"     {p.description}")
            if p.resolution:
                print(f"     Fix: {p.resolution}")
            print()

    if warnings:
        print(f"⚠️  WARNINGS ({len(warnings)}):")
        for p in warnings:
            print(f"  ⚠️  {p.title}")
            print(f"     {p.description}")
            print()

    if info:
        print(f"ℹ️  INFO ({len(info)}):")
        for p in info:
            print(f"  ℹ️  {p.title}")
            print()
