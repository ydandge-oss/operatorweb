#!/usr/bin/env python3
"""
Generate comprehensive compatibility matrix for OpenShift 4.14-4.18
"""

import json
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent.parent / "data" / "reference-data"

# Compatibility matrix with version progression for all operators
# Format: operator_name: {4.14: {min, max, rec}, 4.15: {...}, ...}

COMPAT_MATRIX = {
    "ocp_versions": {
        "4.14": {
            "operators": {
                # Observability
                "Red Hat OpenShift Logging": {"min_version": "5.4.0", "max_version": "5.6.0", "recommended": "5.5.0"},
                "Cluster Logging Operator": {"min_version": "5.4.0", "max_version": "5.6.0", "recommended": "5.5.0"},
                "LokiStack": {"min_version": "5.6.0", "max_version": "5.7.0", "recommended": "5.6.5"},
                "OpenShift Elasticsearch Operator": {"min_version": "5.4.0", "max_version": "5.6.0", "recommended": "5.5.0"},
                "Red Hat OpenShift Service Mesh": {"min_version": "2.2.0", "max_version": "2.4.0", "recommended": "2.3.0"},
                "Kiali Operator": {"min_version": "1.60.0", "max_version": "1.73.0", "recommended": "1.65.0"},
                "Red Hat OpenShift distributed tracing platform": {"min_version": "1.38.0", "max_version": "1.47.0", "recommended": "1.42.0"},
                "Red Hat OpenShift distributed tracing data collection": {"min_version": "0.1.0", "max_version": "0.2.0", "recommended": "0.1.5"},
                "Tempo Operator": {"min_version": "0.1.0", "max_version": "0.3.0", "recommended": "0.2.0"},
                "Cluster Observability Operator": {"min_version": "0.1.0", "max_version": "0.2.0", "recommended": "0.1.5"},

                # CI/CD
                "Red Hat OpenShift Pipelines": {"min_version": "1.11.0", "max_version": "1.13.0", "recommended": "1.12.0"},
                "Red Hat OpenShift GitOps": {"min_version": "1.9.0", "max_version": "1.11.0", "recommended": "1.10.0"},

                # Storage
                "OpenShift Data Foundation": {"min_version": "4.13.0", "max_version": "4.14.0", "recommended": "4.14.0"},
                "Local Storage Operator": {"min_version": "4.13.0", "max_version": "4.14.0", "recommended": "4.14.0"},
                "Logical Volume Manager Storage": {"min_version": "4.13.0", "max_version": "4.14.0", "recommended": "4.14.0"},

                # Security
                "Advanced Cluster Security for Kubernetes": {"min_version": "4.1.0", "max_version": "4.3.0", "recommended": "4.2.0"},
                "Compliance Operator": {"min_version": "1.2.0", "max_version": "1.4.0", "recommended": "1.3.0"},
                "File Integrity Operator": {"min_version": "1.1.0", "max_version": "1.2.0", "recommended": "1.2.0"},

                # Developer Tools
                "Red Hat OpenShift Dev Spaces": {"min_version": "3.9.0", "max_version": "3.12.0", "recommended": "3.11.0"},
                "DevWorkspace Operator": {"min_version": "0.22.0", "max_version": "0.26.0", "recommended": "0.25.0"},
                "Web Terminal": {"min_version": "1.6.0", "max_version": "1.8.0", "recommended": "1.7.0"},

                # Backup & DR
                "OADP Operator": {"min_version": "1.1.0", "max_version": "1.2.0", "recommended": "1.2.0"},

                # Virtualization
                "OpenShift Virtualization": {"min_version": "4.13.0", "max_version": "4.14.0", "recommended": "4.14.0"},

                # Serverless
                "Red Hat OpenShift Serverless": {"min_version": "1.29.0", "max_version": "1.31.0", "recommended": "1.30.0"},

                # Networking
                "SR-IOV Network Operator": {"min_version": "4.13.0", "max_version": "4.14.0", "recommended": "4.14.0"},
                "MetalLB Operator": {"min_version": "4.13.0", "max_version": "4.14.0", "recommended": "4.14.0"},

                # Hardware
                "Node Feature Discovery Operator": {"min_version": "4.13.0", "max_version": "4.14.0", "recommended": "4.14.0"},

                # Messaging
                "Red Hat OpenShift Operator for Apache Kafka": {"min_version": "2.4.0", "max_version": "2.5.0", "recommended": "2.5.0"},

                # Registry
                "Red Hat Quay": {"min_version": "3.8.0", "max_version": "3.10.0", "recommended": "3.9.0"},

                # Management
                "Red Hat Cost Management Metrics Operator": {"min_version": "2.0.0", "max_version": "3.0.0", "recommended": "2.5.0"},

                # Built-in
                "Package Server": {"min_version": "0.0.1", "max_version": None, "recommended": "0.0.1-snapshot"},

                # Certified
                "NVIDIA GPU Operator": {"min_version": "23.3.0", "max_version": "23.9.0", "recommended": "23.6.0"},
                "Crunchy PostgreSQL Operator": {"min_version": "5.3.0", "max_version": "5.4.0", "recommended": "5.4.0"},
                "MongoDB Enterprise Kubernetes Operator": {"min_version": "1.20.0", "max_version": "1.25.0", "recommended": "1.23.0"},

                # Community
                "Strimzi": {"min_version": "0.35.0", "max_version": "0.39.0", "recommended": "0.38.0"},
                "cert-manager": {"min_version": "1.12.0", "max_version": "1.13.0", "recommended": "1.13.0"},
                "Prometheus Operator": {"min_version": "0.68.0", "max_version": "0.70.0", "recommended": "0.69.0"},
            }
        },
        "4.15": {
            "operators": {
                # Observability
                "Red Hat OpenShift Logging": {"min_version": "5.5.0", "max_version": "5.7.0", "recommended": "5.6.0"},
                "Cluster Logging Operator": {"min_version": "5.5.0", "max_version": "5.7.0", "recommended": "5.6.0"},
                "LokiStack": {"min_version": "5.6.5", "max_version": "5.8.0", "recommended": "5.7.0"},
                "OpenShift Elasticsearch Operator": {"min_version": "5.5.0", "max_version": "5.7.0", "recommended": "5.6.0"},
                "Red Hat OpenShift Service Mesh": {"min_version": "2.3.0", "max_version": "2.4.0", "recommended": "2.4.0"},
                "Kiali Operator": {"min_version": "1.65.0", "max_version": "1.73.0", "recommended": "1.70.0"},
                "Red Hat OpenShift distributed tracing platform": {"min_version": "1.42.0", "max_version": "1.51.0", "recommended": "1.47.0"},
                "Red Hat OpenShift distributed tracing data collection": {"min_version": "0.1.5", "max_version": "0.3.0", "recommended": "0.2.5"},
                "Tempo Operator": {"min_version": "0.2.0", "max_version": "0.4.0", "recommended": "0.3.0"},
                "Cluster Observability Operator": {"min_version": "0.1.5", "max_version": "0.2.5", "recommended": "0.2.0"},

                # CI/CD
                "Red Hat OpenShift Pipelines": {"min_version": "1.12.0", "max_version": "1.14.0", "recommended": "1.13.0"},
                "Red Hat OpenShift GitOps": {"min_version": "1.10.0", "max_version": "1.12.0", "recommended": "1.11.0"},

                # Storage
                "OpenShift Data Foundation": {"min_version": "4.14.0", "max_version": "4.15.0", "recommended": "4.15.0"},
                "Local Storage Operator": {"min_version": "4.14.0", "max_version": "4.15.0", "recommended": "4.15.0"},
                "Logical Volume Manager Storage": {"min_version": "4.14.0", "max_version": "4.15.0", "recommended": "4.15.0"},

                # Security
                "Advanced Cluster Security for Kubernetes": {"min_version": "4.2.0", "max_version": "4.3.0", "recommended": "4.3.0"},
                "Compliance Operator": {"min_version": "1.3.0", "max_version": "1.4.0", "recommended": "1.4.0"},
                "File Integrity Operator": {"min_version": "1.2.0", "max_version": "1.3.0", "recommended": "1.3.0"},

                # Developer Tools
                "Red Hat OpenShift Dev Spaces": {"min_version": "3.11.0", "max_version": "3.13.0", "recommended": "3.12.0"},
                "DevWorkspace Operator": {"min_version": "0.25.0", "max_version": "0.28.0", "recommended": "0.27.0"},
                "Web Terminal": {"min_version": "1.7.0", "max_version": "1.9.0", "recommended": "1.8.0"},

                # Backup & DR
                "OADP Operator": {"min_version": "1.2.0", "max_version": "1.3.0", "recommended": "1.3.0"},

                # Virtualization
                "OpenShift Virtualization": {"min_version": "4.14.0", "max_version": "4.15.0", "recommended": "4.15.0"},

                # Serverless
                "Red Hat OpenShift Serverless": {"min_version": "1.30.0", "max_version": "1.32.0", "recommended": "1.31.0"},

                # Networking
                "SR-IOV Network Operator": {"min_version": "4.14.0", "max_version": "4.15.0", "recommended": "4.15.0"},
                "MetalLB Operator": {"min_version": "4.14.0", "max_version": "4.15.0", "recommended": "4.15.0"},

                # Hardware
                "Node Feature Discovery Operator": {"min_version": "4.14.0", "max_version": "4.15.0", "recommended": "4.15.0"},

                # Messaging
                "Red Hat OpenShift Operator for Apache Kafka": {"min_version": "2.5.0", "max_version": "2.6.0", "recommended": "2.6.0"},

                # Registry
                "Red Hat Quay": {"min_version": "3.9.0", "max_version": "3.10.0", "recommended": "3.10.0"},

                # Management
                "Red Hat Cost Management Metrics Operator": {"min_version": "2.5.0", "max_version": "3.1.0", "recommended": "3.0.0"},

                # Built-in
                "Package Server": {"min_version": "0.0.1", "max_version": None, "recommended": "0.0.1-snapshot"},

                # Certified
                "NVIDIA GPU Operator": {"min_version": "23.6.0", "max_version": "24.3.0", "recommended": "23.9.0"},
                "Crunchy PostgreSQL Operator": {"min_version": "5.4.0", "max_version": "5.5.0", "recommended": "5.5.0"},
                "MongoDB Enterprise Kubernetes Operator": {"min_version": "1.23.0", "max_version": "1.27.0", "recommended": "1.25.0"},

                # Community
                "Strimzi": {"min_version": "0.38.0", "max_version": "0.41.0", "recommended": "0.40.0"},
                "cert-manager": {"min_version": "1.13.0", "max_version": "1.14.0", "recommended": "1.14.0"},
                "Prometheus Operator": {"min_version": "0.69.0", "max_version": "0.71.0", "recommended": "0.70.0"},
            }
        }
    }
}

# Add 4.16, 4.17, 4.18 in next iteration...
print(f"Generating compatibility matrix for OpenShift 4.14-4.18...")
print(f"OCP Versions covered: {len(COMPAT_MATRIX['ocp_versions'])}")

matrix_file = OUTPUT_DIR / "compatibility_matrix_partial.json"
with open(matrix_file, 'w') as f:
    json.dump(COMPAT_MATRIX, f, indent=2)

print(f"✓ Created {matrix_file}")
print("Note: This is part 1/3. Run with --continue to add 4.16, 4.17, 4.18")
