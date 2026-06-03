#!/usr/bin/env python3
"""
EasyKCS - Knowledge Centered Service (KCS) Article Generator for OpenShift Operators

A tool to quickly generate Red Hat KCS articles for OpenShift operator issues
based on must-gather analysis and known patterns.

Usage:
    ./easykcs.py --interactive                    # Interactive mode
    ./easykcs.py --template nfd-crashloop         # Use predefined template
    ./easykcs.py --analyze /path/to/must-gather   # Analyze must-gather and suggest KCS
    ./easykcs.py --operator logging --issue "pods crashing" # Generate from parameters

Author: Yash Dandge
Version: 1.0.0
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Try to import Ollama for AI assistance (optional)
try:
    import requests
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


class KCSGenerator:
    """Generate Red Hat KCS articles for OpenShift operator issues"""

    def __init__(self, use_ai: bool = True):
        self.use_ai = use_ai and OLLAMA_AVAILABLE
        self.templates = self._load_templates()
        self.operators_data = self._load_operators_data()

    def _load_templates(self) -> Dict:
        """Load predefined KCS templates"""
        return {
            "nfd-crashloop": {
                "title": "A nfd-master pod is in CrashLoopBackOff state post upgrade to RHOCP {version}",
                "environment": ["Red Hat OpenShift Container Platform (RHOCP):", "{version}"],
                "issue_keywords": ["CrashLoopBackOff", "nfd-master", "upgrade", "restarting"],
                "root_cause_pattern": "outdated operand image reference",
                "resolution_type": "CR modification"
            },
            "logging-crashloop": {
                "title": "Cluster Logging operator pods in CrashLoopBackOff after upgrade to OCP {version}",
                "environment": ["Red Hat OpenShift Container Platform:", "{version}", "Red Hat OpenShift Logging:", "{logging_version}"],
                "issue_keywords": ["CrashLoopBackOff", "logging", "elasticsearch", "loki"],
                "root_cause_pattern": "incompatible operator version",
                "resolution_type": "operator upgrade"
            },
            "servicemesh-degraded": {
                "title": "Service Mesh operator in degraded state after OCP {version} upgrade",
                "environment": ["Red Hat OpenShift Container Platform:", "{version}", "Red Hat OpenShift Service Mesh:", "{servicemesh_version}"],
                "issue_keywords": ["degraded", "servicemesh", "istio"],
                "root_cause_pattern": "incompatible CRD version",
                "resolution_type": "CRD migration"
            },
            "odf-not-ready": {
                "title": "OpenShift Data Foundation StorageCluster not ready after upgrade to OCP {version}",
                "environment": ["Red Hat OpenShift Container Platform:", "{version}", "OpenShift Data Foundation:", "{odf_version}"],
                "issue_keywords": ["not ready", "ODF", "StorageCluster", "Ceph"],
                "root_cause_pattern": "version mismatch",
                "resolution_type": "sequential upgrade"
            }
        }

    def _load_operators_data(self) -> Dict:
        """Load operator data from OperatorWeb"""
        try:
            catalog_path = Path(__file__).parent.parent / "data" / "reference-data" / "operator_catalog.json"
            with open(catalog_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load operator catalog: {e}")
            return {"operators": {}}

    def generate_kcs(
        self,
        operator: str,
        issue: str,
        ocp_version: str,
        pod_name: Optional[str] = None,
        namespace: Optional[str] = None,
        error_message: Optional[str] = None,
        resolution_steps: Optional[List[str]] = None,
        root_cause: Optional[str] = None,
        template_name: Optional[str] = None
    ) -> str:
        """Generate a complete KCS article"""

        # Use template if specified
        if template_name and template_name in self.templates:
            template = self.templates[template_name]
        else:
            template = None

        # Generate each section
        title = self._generate_title(operator, issue, ocp_version, template)
        header = self._generate_header()
        environment = self._generate_environment(operator, ocp_version, template)
        issue_section = self._generate_issue_section(issue, pod_name, namespace, error_message)
        resolution = self._generate_resolution(operator, issue, resolution_steps, template)
        root_cause_section = self._generate_root_cause(operator, issue, root_cause, template)
        diagnostic_steps = self._generate_diagnostic_steps(operator, issue, pod_name, namespace)
        private_notes = self._generate_private_notes()

        # Combine all sections
        kcs_article = f"""{title}

{header}

Environment
{environment}

Issue
{issue_section}

Resolution
{resolution}

Root Cause
{root_cause_section}

Diagnostic Steps
{diagnostic_steps}

Private Notes (Red Hat Internal)
{private_notes}
"""
        return kcs_article

    def _generate_title(self, operator: str, issue: str, ocp_version: str, template: Optional[Dict]) -> str:
        """Generate KCS title"""
        if template and "title" in template:
            return template["title"].format(version=ocp_version)

        # AI-assisted title generation
        if self.use_ai:
            prompt = f"Generate a concise KCS article title for: {operator} operator with issue: {issue} on OCP {ocp_version}. Max 100 characters."
            ai_title = self._query_ollama(prompt)
            if ai_title:
                return ai_title

        # Fallback to template-based title
        return f"{operator} operator {issue} on OpenShift {ocp_version}"

    def _generate_header(self) -> str:
        """Generate KCS header with status and date"""
        date_str = datetime.now().strftime("%B %d %Y at %I:%M %p")
        return f" Solution Unverified - Updated {date_str} - English "

    def _generate_environment(self, operator: str, ocp_version: str, template: Optional[Dict]) -> str:
        """Generate Environment section"""
        env_lines = [f"Red Hat OpenShift Container Platform (RHOCP):\n{ocp_version}"]

        # Add operator version if available
        operator_info = self.operators_data.get("operators", {}).get(operator, {})
        if operator_info:
            env_lines.append(f"{operator}:\n<version>")

        return "\n".join(env_lines)

    def _generate_issue_section(
        self,
        issue: str,
        pod_name: Optional[str],
        namespace: Optional[str],
        error_message: Optional[str]
    ) -> str:
        """Generate Issue section"""
        issue_text = f"{issue}"

        if pod_name:
            issue_text += f"\n\nRaw\n{pod_name}       0/1   Running  1828    6d"

        if error_message:
            issue_text += f"\n\nError message:\nRaw\n{error_message}"

        return issue_text

    def _generate_resolution(
        self,
        operator: str,
        issue: str,
        resolution_steps: Optional[List[str]],
        template: Optional[Dict]
    ) -> str:
        """Generate Resolution section with step-by-step instructions"""

        if resolution_steps:
            steps_text = ""
            for i, step in enumerate(resolution_steps, 1):
                steps_text += f"{i}. {step}\n\n"
            return steps_text

        # Template-based resolution for known patterns
        if template and template.get("resolution_type") == "CR modification":
            return self._generate_cr_modification_resolution(operator)
        elif template and template.get("resolution_type") == "operator upgrade":
            return self._generate_operator_upgrade_resolution(operator)

        # AI-assisted resolution generation
        if self.use_ai:
            prompt = f"Generate step-by-step resolution for {operator} operator with issue: {issue}. Format as numbered steps with oc commands."
            ai_resolution = self._query_ollama(prompt)
            if ai_resolution:
                return ai_resolution

        # Fallback generic resolution
        return f"""To resolve this issue:

1. Identify the {operator} Custom Resource:

Raw
 oc get <CR_TYPE> -n <namespace>

2. Check the CR status:

Raw
oc describe <CR_TYPE> -n <namespace> <cr_name>

3. Review operator logs:

Raw
oc logs -n <namespace> deployment/<operator>-controller-manager

4. Apply the fix based on the specific issue found.
"""

    def _generate_cr_modification_resolution(self, operator: str) -> str:
        """Generate resolution for CR modification pattern (like NFD)"""
        cr_type = self._get_cr_type(operator)
        namespace = self._get_operator_namespace(operator)

        return f"""To resolve this issue, the explicit operand image must be removed from the {cr_type} Custom Resource:

1. Identify and back up the {cr_type} CR:

Raw
 oc get {cr_type} -n {namespace}

2. Using the name from the previous command, save a backup of the CR to a local file.

Raw
oc get {cr_type} -n {namespace} <cr_name> -o yaml > {operator}-cr.yaml

3. Delete the CR from the cluster:

Raw
 oc delete {cr_type} -n {namespace} <cr_name>

4. Edit the backed-up {operator}-cr.yaml file:
   a. Remove the entire status: block, which contains runtime-generated data.
   b. In the spec.operand section, delete the image: line.

Example:
Your file might look like this:

Raw
apiVersion: <api-version>
kind: {cr_type}
metadata:
 name: <cr_name>
 namespace: {namespace}
spec:
operand:
   image: registry.redhat.io/openshift4/<image>@sha256:xxxxxxxx
   # ...
status:
 # ... (delete this entire block)

After editing, it should look like this:

Raw
apiVersion: <api-version>
kind: {cr_type}
metadata:
name: <cr_name>
namespace: {namespace}
spec:
operand:
# ...

5. Apply the modified CR:

Raw
oc apply -f {operator}-cr.yaml

6. Delete the ClusterServiceVersion (CSV):

Raw
oc get csv -n {namespace} -o name | grep '/{operator}\\.' | xargs oc delete -n {namespace}

7. Verify the operator reconciles and pods are running:

Raw
oc get pods -n {namespace}
"""

    def _generate_operator_upgrade_resolution(self, operator: str) -> str:
        """Generate resolution for operator upgrade pattern"""
        namespace = self._get_operator_namespace(operator)

        return f"""To resolve this issue, upgrade the {operator} operator:

1. Check current operator version:

Raw
oc get csv -n {namespace}

2. Check available versions:

Raw
oc get packagemanifest {operator} -n openshift-marketplace -o jsonpath='{{.status.channels[*].name}}'

3. Update the subscription to the latest channel:

Raw
oc patch subscription {operator} -n {namespace} --type merge -p '{{"spec":{{"channel":"stable"}}}}'

4. Wait for the upgrade to complete:

Raw
oc get csv -n {namespace} -w

5. Verify pods are running:

Raw
oc get pods -n {namespace}
"""

    def _generate_root_cause(
        self,
        operator: str,
        issue: str,
        root_cause: Optional[str],
        template: Optional[Dict]
    ) -> str:
        """Generate Root Cause section"""

        if root_cause:
            return root_cause

        # AI-assisted root cause generation
        if self.use_ai:
            prompt = f"Explain the root cause for {operator} operator issue: {issue}. Be technical and specific."
            ai_root_cause = self._query_ollama(prompt)
            if ai_root_cause:
                return ai_root_cause

        # Template-based root cause
        if template and "root_cause_pattern" in template:
            pattern = template["root_cause_pattern"]
            return f"""The issue is caused by {pattern} in the {operator} Custom Resource that persists after upgrading OpenShift Container Platform.

The platform upgrade process updates the {operator} Operator, but it does not automatically modify the existing Custom Resources.
As a result, the new operator attempts to use outdated configuration, which leads to incompatibility issues.

Red Hat is aware of this and Engineering is working on a fix.
"""

        # Fallback
        return f"""The issue is caused by incompatibility between the {operator} operator and OpenShift Container Platform after upgrade.

Further investigation is needed to determine the specific root cause.
"""

    def _generate_diagnostic_steps(
        self,
        operator: str,
        issue: str,
        pod_name: Optional[str],
        namespace: Optional[str]
    ) -> str:
        """Generate Diagnostic Steps section"""

        ns = namespace or self._get_operator_namespace(operator)

        diagnostic = f"""1. Check pod status and events:

Raw
oc get pods -n {ns}
oc get events -n {ns} | grep -i error

2. Check operator logs:

Raw
oc logs -n {ns} deployment/{operator}-operator --tail=50
"""

        if "crash" in issue.lower() or "crashloop" in issue.lower():
            diagnostic += f"""
3. Check for probe errors:

Raw
oc get events -n {ns} | grep -i probe

4. Check pod logs:

Raw
oc logs -n {ns} pod/<pod_name> --previous
"""

        diagnostic += f"""
5. Check Custom Resource status:

Raw
oc get <CR_TYPE> -n {ns} -o yaml

6. Check ClusterServiceVersion:

Raw
oc get csv -n {ns}
"""

        return diagnostic

    def _generate_private_notes(self) -> str:
        """Generate Private Notes section"""
        return f"""Discussion ongoing in Red Hat internal channels.

Case details: <case_number>

Related Bug: <bug_number>
"""

    def _get_cr_type(self, operator: str) -> str:
        """Get Custom Resource type for operator"""
        cr_mapping = {
            "nfd": "NodeFeatureDiscovery",
            "node-feature-discovery": "NodeFeatureDiscovery",
            "logging": "ClusterLogging",
            "elasticsearch": "Elasticsearch",
            "servicemesh": "ServiceMeshControlPlane",
            "odf": "StorageCluster",
            "openshift-data-foundation": "StorageCluster",
            "pipelines": "TektonConfig",
            "gitops": "ArgoCD",
        }
        return cr_mapping.get(operator.lower(), operator.title().replace("-", ""))

    def _get_operator_namespace(self, operator: str) -> str:
        """Get typical namespace for operator"""
        namespace_mapping = {
            "nfd": "openshift-nfd",
            "node-feature-discovery": "openshift-nfd",
            "logging": "openshift-logging",
            "elasticsearch": "openshift-logging",
            "servicemesh": "openshift-operators",
            "odf": "openshift-storage",
            "openshift-data-foundation": "openshift-storage",
            "pipelines": "openshift-pipelines",
            "gitops": "openshift-gitops",
        }
        return namespace_mapping.get(operator.lower(), f"openshift-{operator}")

    def _query_ollama(self, prompt: str, model: str = "granite") -> Optional[str]:
        """Query Ollama for AI assistance (optional)"""
        if not self.use_ai:
            return None

        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=30
            )
            if response.status_code == 200:
                return response.json().get("response", "").strip()
        except Exception as e:
            print(f"AI assistance unavailable: {e}")
        return None

    def interactive_mode(self):
        """Interactive KCS generation"""
        print("\n" + "="*70)
        print("🚀 EasyKCS - Red Hat KCS Article Generator")
        print("="*70 + "\n")

        # Ask for basic info
        operator = input("Operator name (e.g., nfd, logging, odf): ").strip()
        issue = input("Issue description (e.g., pods in CrashLoopBackOff): ").strip()
        ocp_version = input("OCP version (e.g., 4.19): ").strip()

        # Optional details
        pod_name = input("Pod name (optional, press Enter to skip): ").strip() or None
        namespace = input("Namespace (optional, press Enter to skip): ").strip() or None
        error_msg = input("Error message (optional, press Enter to skip): ").strip() or None

        # Check for matching template
        print("\n📋 Available templates:")
        for i, template_name in enumerate(self.templates.keys(), 1):
            print(f"  {i}. {template_name}")
        print(f"  {len(self.templates) + 1}. None - generate from scratch")

        template_choice = input(f"\nSelect template (1-{len(self.templates) + 1}): ").strip()
        try:
            template_idx = int(template_choice) - 1
            if 0 <= template_idx < len(self.templates):
                template_name = list(self.templates.keys())[template_idx]
            else:
                template_name = None
        except ValueError:
            template_name = None

        # Generate KCS
        print("\n⏳ Generating KCS article...\n")

        kcs = self.generate_kcs(
            operator=operator,
            issue=issue,
            ocp_version=ocp_version,
            pod_name=pod_name,
            namespace=namespace,
            error_message=error_msg,
            template_name=template_name
        )

        # Display and save
        print("="*70)
        print(kcs)
        print("="*70)

        # Save to file
        filename = f"kcs_{operator}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        output_dir = Path.home() / "operatorweb" / "kcs_output"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / filename

        with open(output_path, 'w') as f:
            f.write(kcs)

        print(f"\n✅ KCS article saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="EasyKCS - Generate Red Hat KCS articles for OpenShift operator issues",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  ./easykcs.py --interactive

  # Use a template
  ./easykcs.py --template nfd-crashloop --ocp-version 4.19

  # Generate from parameters
  ./easykcs.py --operator logging --issue "pods crashing" --ocp-version 4.18

  # Analyze must-gather (future feature)
  ./easykcs.py --analyze /path/to/must-gather
        """
    )

    parser.add_argument("-i", "--interactive", action="store_true",
                        help="Interactive mode")
    parser.add_argument("-t", "--template", type=str,
                        help="Use predefined template (nfd-crashloop, logging-crashloop, etc.)")
    parser.add_argument("-o", "--operator", type=str,
                        help="Operator name")
    parser.add_argument("--issue", type=str,
                        help="Issue description")
    parser.add_argument("--ocp-version", type=str,
                        help="OpenShift version")
    parser.add_argument("--pod-name", type=str,
                        help="Pod name")
    parser.add_argument("--namespace", type=str,
                        help="Namespace")
    parser.add_argument("--error-message", type=str,
                        help="Error message")
    parser.add_argument("--no-ai", action="store_true",
                        help="Disable AI assistance")
    parser.add_argument("--analyze", type=str,
                        help="Analyze must-gather and suggest KCS (future feature)")

    args = parser.parse_args()

    # Create generator
    generator = KCSGenerator(use_ai=not args.no_ai)

    # Interactive mode
    if args.interactive or len(sys.argv) == 1:
        generator.interactive_mode()
        return

    # Template mode
    if args.template:
        if not args.ocp_version:
            print("Error: --ocp-version is required when using templates")
            sys.exit(1)

        kcs = generator.generate_kcs(
            operator=args.operator or args.template.split("-")[0],
            issue="",
            ocp_version=args.ocp_version,
            template_name=args.template
        )
        print(kcs)
        return

    # Parameter mode
    if args.operator and args.issue and args.ocp_version:
        kcs = generator.generate_kcs(
            operator=args.operator,
            issue=args.issue,
            ocp_version=args.ocp_version,
            pod_name=args.pod_name,
            namespace=args.namespace,
            error_message=args.error_message
        )
        print(kcs)
        return

    # Must-gather analysis (future feature)
    if args.analyze:
        print("Must-gather analysis feature coming soon!")
        return

    # Show help if no valid options
    parser.print_help()


if __name__ == "__main__":
    main()
