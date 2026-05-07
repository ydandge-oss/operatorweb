"""
Recommendations Engine

Generates actionable recommendations based on detected problems.
"""

import logging
from typing import List, Dict
from packaging import version

logger = logging.getLogger(__name__)


class Recommendation:
    """Represents an actionable recommendation"""

    def __init__(self, title: str, description: str,
                 operator: str = None, priority: str = "medium",
                 risk: str = "medium", time_estimate: str = "15-30 min",
                 steps: List[str] = None, yaml_snippet: str = None,
                 category: str = "upgrade"):
        self.title = title
        self.description = description
        self.operator = operator
        self.priority = priority  # critical, high, medium, low
        self.risk = risk  # low, medium, high
        self.time_estimate = time_estimate
        self.steps = steps or []
        self.yaml_snippet = yaml_snippet
        self.category = category  # upgrade, configuration, troubleshooting

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "title": self.title,
            "description": self.description,
            "operator": self.operator,
            "priority": self.priority,
            "risk": self.risk,
            "time_estimate": self.time_estimate,
            "steps": self.steps,
            "yaml_snippet": self.yaml_snippet,
            "category": self.category
        }


class RecommendationsEngine:
    """Generates recommendations based on problems"""

    def generate_recommendations(self, problems: List, cluster_state) -> List[Recommendation]:
        """
        Generate recommendations for all detected problems

        Args:
            problems: List of Problem objects
            cluster_state: ClusterState object

        Returns:
            List of Recommendation objects
        """
        recommendations = []

        logger.info(f"Generating recommendations for {len(problems)} problems")

        for problem in problems:
            recs = self._generate_for_problem(problem, cluster_state)
            recommendations.extend(recs)

        # Remove duplicates
        recommendations = self._deduplicate(recommendations)

        logger.info(f"Generated {len(recommendations)} unique recommendations")
        return recommendations

    def _generate_for_problem(self, problem, cluster_state) -> List[Recommendation]:
        """Generate recommendations for a specific problem"""
        recommendations = []

        # Handle incompatibility issues
        if "incompatible with OCP" in problem.title.lower():
            rec = self._create_upgrade_recommendation(problem, cluster_state)
            if rec:
                recommendations.append(rec)

        # Handle failed operators
        elif "failed state" in problem.title.lower():
            rec = self._create_troubleshooting_recommendation(problem)
            if rec:
                recommendations.append(rec)

        # Handle degraded operators
        elif "degraded" in problem.title.lower():
            rec = self._create_recovery_recommendation(problem)
            if rec:
                recommendations.append(rec)

        # Handle performance issues
        elif "performance" in problem.description.lower():
            rec = self._create_performance_recommendation(problem)
            if rec:
                recommendations.append(rec)

        # Handle storage issues
        elif "storage" in problem.description.lower():
            rec = self._create_storage_recommendation(problem)
            if rec:
                recommendations.append(rec)

        return recommendations

    def _create_upgrade_recommendation(self, problem, cluster_state) -> Recommendation:
        """Create operator upgrade recommendation"""

        # Extract target version from problem resolution
        target_version = None
        if problem.resolution:
            # Parse "Upgrade X to version Y.Y.Y or later"
            import re
            match = re.search(r'version\s+([\d.]+)', problem.resolution)
            if match:
                target_version = match.group(1)

        steps = [
            f"1. Backup current {problem.operator} configuration",
            f"2. Check upgrade prerequisites and breaking changes",
            f"3. Update operator subscription to version {target_version or 'latest'}",
            f"4. Monitor operator status: oc get csv -n <namespace>",
            f"5. Verify operator functionality after upgrade",
            f"6. Check dependent applications are working"
        ]

        yaml_snippet = f"""apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: {problem.operator.lower().replace(' ', '-')}
  namespace: openshift-operators
spec:
  channel: stable
  name: {problem.operator.lower().replace(' ', '-')}
  source: redhat-operators
  sourceNamespace: openshift-marketplace
  installPlanApproval: Automatic
  # Update to target version: {target_version or 'latest'}
"""

        return Recommendation(
            title=f"Upgrade {problem.operator}",
            description=f"Upgrade {problem.operator} to version {target_version or 'compatible version'} "
                       f"for compatibility with target OpenShift version",
            operator=problem.operator,
            priority="critical" if problem.severity == "critical" else "high",
            risk="low",
            time_estimate="15-20 min",
            steps=steps,
            yaml_snippet=yaml_snippet,
            category="upgrade"
        )

    def _create_troubleshooting_recommendation(self, problem) -> Recommendation:
        """Create troubleshooting recommendation for failed operator"""

        steps = [
            f"1. Check operator pod status: oc get pods -n <namespace>",
            f"2. View operator logs: oc logs -n <namespace> deployment/{problem.operator}",
            f"3. Check operator events: oc get events -n <namespace> --sort-by='.lastTimestamp'",
            f"4. Verify prerequisites (StorageClass, resources, dependencies)",
            f"5. Check operator subscription: oc get subscription -n <namespace>",
            f"6. If needed, delete and reinstall operator"
        ]

        return Recommendation(
            title=f"Troubleshoot {problem.operator}",
            description=f"Investigate and fix {problem.operator} failure",
            operator=problem.operator,
            priority="critical",
            risk="medium",
            time_estimate="30-60 min",
            steps=steps,
            category="troubleshooting"
        )

    def _create_recovery_recommendation(self, problem) -> Recommendation:
        """Create recovery recommendation for degraded operator"""

        steps = [
            f"1. Check operator status: oc get csv -n <namespace>",
            f"2. Review operator conditions for specific issues",
            f"3. Restart operator pods if needed",
            f"4. Verify all custom resources are valid",
            f"5. Check resource quotas and limits",
            f"6. Monitor recovery progress"
        ]

        return Recommendation(
            title=f"Recover {problem.operator}",
            description=f"Restore {problem.operator} to healthy state",
            operator=problem.operator,
            priority="high",
            risk="low",
            time_estimate="15-30 min",
            steps=steps,
            category="troubleshooting"
        )

    def _create_performance_recommendation(self, problem) -> Recommendation:
        """Create performance optimization recommendation"""

        steps = [
            "1. Analyze current resource usage patterns",
            "2. Review operator performance metrics",
            "3. Implement recommended configuration changes",
            "4. Monitor performance improvements",
            "5. Document baseline vs optimized metrics"
        ]

        return Recommendation(
            title=f"Optimize {problem.operator} Performance",
            description="Apply performance optimizations to improve operator efficiency",
            operator=problem.operator,
            priority="medium",
            risk="low",
            time_estimate="20-30 min",
            steps=steps,
            category="configuration"
        )

    def _create_storage_recommendation(self, problem) -> Recommendation:
        """Create storage optimization recommendation"""

        operator_name = problem.operator or "operator"

        steps = [
            "1. Identify current storage configuration",
            "2. Create SSD-backed StorageClass if not exists",
            "3. Backup existing data",
            "4. Migrate to SSD storage",
            "5. Verify performance improvements",
            "6. Update monitoring thresholds"
        ]

        yaml_snippet = """apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-ssd
provisioner: kubernetes.io/aws-ebs  # or your cloud provider
parameters:
  type: gp3  # SSD type
  iopsPerGB: "50"
  fsType: ext4
volumeBindingMode: WaitForFirstConsumer
"""

        return Recommendation(
            title=f"Migrate {operator_name} to SSD Storage",
            description="Move to SSD-backed storage for 10x performance improvement",
            operator=operator_name,
            priority="medium",
            risk="medium",
            time_estimate="30-45 min",
            steps=steps,
            yaml_snippet=yaml_snippet,
            category="configuration"
        )

    def _deduplicate(self, recommendations: List[Recommendation]) -> List[Recommendation]:
        """Remove duplicate recommendations"""
        seen = set()
        unique = []

        for rec in recommendations:
            key = (rec.title, rec.operator)
            if key not in seen:
                seen.add(key)
                unique.append(rec)

        return unique


def generate_recommendations(problems: List, cluster_state) -> List[Recommendation]:
    """
    Convenience function to generate recommendations

    Args:
        problems: List of Problem objects
        cluster_state: ClusterState object

    Returns:
        List of Recommendation objects
    """
    engine = RecommendationsEngine()
    return engine.generate_recommendations(problems, cluster_state)


# Test functionality
if __name__ == "__main__":
    import sys
    import os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

    from parsers.mustgather_parser import parse_mustgather
    from backend.analyzers.problem_detector import detect_problems

    if len(sys.argv) < 2:
        print("Usage: python recommendations_engine.py <path-to-must-gather.tar.gz> [target-ocp-version]")
        sys.exit(1)

    archive_path = sys.argv[1]
    target_version = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Parsing must-gather: {archive_path}")
    cluster_state = parse_mustgather(archive_path)

    print(f"Detecting problems...")
    problems = detect_problems(cluster_state, target_version)

    print(f"Generating recommendations...")
    recommendations = generate_recommendations(problems, cluster_state)

    print(f"\n{'='*60}")
    print(f"RECOMMENDATIONS: {len(recommendations)}")
    print(f"{'='*60}\n")

    # Group by priority
    critical = [r for r in recommendations if r.priority == "critical"]
    high = [r for r in recommendations if r.priority == "high"]
    medium = [r for r in recommendations if r.priority == "medium"]

    if critical:
        print(f"🔴 CRITICAL PRIORITY ({len(critical)}):\n")
        for r in critical:
            print(f"  {r.title}")
            print(f"  {r.description}")
            print(f"  Risk: {r.risk} | Time: {r.time_estimate}")
            print(f"\n  Steps:")
            for step in r.steps:
                print(f"    {step}")
            print()

    if high:
        print(f"⚠️  HIGH PRIORITY ({len(high)}):\n")
        for r in high:
            print(f"  {r.title}")
            print(f"  {r.description}")
            print()

    if medium:
        print(f"💡 MEDIUM PRIORITY ({len(medium)}):\n")
        for r in medium:
            print(f"  {r.title}")
            print()
