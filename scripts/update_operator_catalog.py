#!/usr/bin/env python3
"""
Update operator catalog with latest information from Red Hat official sources.
"""

import json
from pathlib import Path

OPERATOR_CATALOG = {
    "metadata": {
        "last_updated": "2026-05-26",
        "source": "Red Hat OperatorHub and Official Documentation",
        "total_operators": 50
    },
    "operators": {
        # Observability - Logging
        "Red Hat OpenShift Logging": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Aggregates logs from nodes and applications running inside your cluster",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/observability/logging",
            "category": "Observability",
            "lifecycle": "Platform Agnostic",
            "notes": "Logging 6.0+ requires OCP 4.17+"
        },
        "Loki operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Log aggregation system - recommended replacement for Elasticsearch",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/observability/logging#cluster-logging-loki",
            "category": "Observability",
            "lifecycle": "Platform Agnostic"
        },
        "OpenShift Elasticsearch Operator": {
            "source": "redhat",
            "support": "Red Hat Supported (Deprecated)",
            "description": "Elasticsearch cluster for logging - deprecated, migrate to LokiStack",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.14/html/logging",
            "category": "Observability",
            "deprecated": True,
            "deprecation_note": "Deprecated in Logging 5.8. Migrate to LokiStack. Will be removed in Logging 6.0",
            "lifecycle": "Deprecated"
        },

        # Observability - Distributed Tracing
        "Red Hat OpenShift distributed tracing platform": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Distributed tracing platform based on Jaeger and OpenTelemetry",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/distributed_tracing",
            "category": "Observability",
            "lifecycle": "Platform Agnostic"
        },
        "Red Hat OpenShift distributed tracing data collection": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "OpenTelemetry Collector for collecting distributed tracing data",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/distributed_tracing",
            "category": "Observability",
            "lifecycle": "Platform Agnostic"
        },
        "Tempo Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Grafana Tempo for distributed tracing with object storage backend",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/distributed_tracing#distributed-tracing-platform-tempo",
            "category": "Observability",
            "lifecycle": "Platform Agnostic"
        },

        # Service Mesh
        "Red Hat OpenShift Service Mesh": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Service mesh based on Istio for microservices communication",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/service_mesh",
            "category": "Networking",
            "lifecycle": "Platform Agnostic"
        },
        "Kiali": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Service mesh observability and configuration console",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/service_mesh",
            "category": "Observability",
            "lifecycle": "Platform Agnostic"
        },

        # CI/CD
        "Red Hat OpenShift Pipelines": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Cloud-native CI/CD pipelines based on Tekton",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_openshift_pipelines/1.20",
            "category": "CI/CD",
            "lifecycle": "Rolling Stream"
        },
        "Red Hat OpenShift GitOps": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "GitOps workflow engine based on Argo CD",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_openshift_gitops/1.20",
            "category": "CI/CD",
            "lifecycle": "Rolling Stream"
        },
        "builds for Red Hat OpenShift": {
            "source": "redhat",
            "support": "Red Hat Supported (Tech Preview)",
            "description": "Shipwright Builds for building container images on OpenShift",
            "documentation": "https://docs.openshift.com/container-platform/4.17/cicd/builds",
            "category": "CI/CD",
            "lifecycle": "Platform Agnostic"
        },

        # Storage
        "OpenShift Data Foundation": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Software-defined storage based on Ceph and Rook",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_openshift_data_foundation",
            "category": "Storage",
            "lifecycle": "Platform Aligned"
        },
        "local storage operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages local storage devices for StatefulSets",
            "documentation": "https://docs.openshift.com/container-platform/4.17/storage/persistent_storage/persistent-storage-local.html",
            "category": "Storage",
            "lifecycle": "Platform Aligned"
        },
        "logical volume manager storage": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "LVM-based local storage for containerized workloads",
            "documentation": "https://docs.openshift.com/container-platform/4.17/storage/persistent_storage/persistent_storage_local/persistent-storage-using-lvms.html",
            "category": "Storage",
            "lifecycle": "Platform Aligned"
        },
        "VolSync": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Asynchronous volume replication for disaster recovery",
            "documentation": "https://access.redhat.com/documentation/en-us/red_hat_openshift_data_foundation",
            "category": "Storage",
            "lifecycle": "Platform Agnostic"
        },

        # Security
        "Advanced Cluster Security for Kubernetes": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Kubernetes-native security platform for DevSecOps",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_advanced_cluster_security_for_kubernetes",
            "category": "Security",
            "lifecycle": "Platform Agnostic"
        },
        "Compliance Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Scans clusters for compliance with security benchmarks",
            "documentation": "https://docs.openshift.com/container-platform/4.17/security/compliance_operator/co-overview.html",
            "category": "Security",
            "lifecycle": "Platform Aligned"
        },
        "File Integrity Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Monitors file system integrity using AIDE",
            "documentation": "https://docs.openshift.com/container-platform/4.17/security/file_integrity_operator/file-integrity-operator-understanding.html",
            "category": "Security",
            "lifecycle": "Platform Aligned"
        },
        "Gatekeeper operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Policy controller using OPA (Open Policy Agent)",
            "documentation": "https://docs.openshift.com/container-platform/4.17/security/gatekeeper-operator/gatekeeper-operator-overview.html",
            "category": "Security",
            "lifecycle": "Platform Agnostic"
        },

        # Developer Tools
        "Red Hat OpenShift Dev Spaces": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Cloud development environments based on Eclipse Che",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_openshift_dev_spaces",
            "category": "Developer Tools",
            "lifecycle": "Platform Agnostic",
            "notes": "Dev Spaces 3.25+ supports OCP 4.16+"
        },
        "DevWorkspace Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages cloud development workspaces",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_openshift_dev_spaces",
            "category": "Developer Tools",
            "lifecycle": "Platform Agnostic"
        },
        "Web Terminal": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Web-based terminal access to OpenShift clusters",
            "documentation": "https://docs.openshift.com/container-platform/4.17/web_console/web_terminal/odc-using-web-terminal.html",
            "category": "Developer Tools",
            "lifecycle": "Platform Aligned"
        },

        # Backup & Disaster Recovery
        "OADP Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "OpenShift API for Data Protection - backup and restore based on Velero",
            "documentation": "https://docs.openshift.com/container-platform/4.17/backup_and_restore/application_backup_and_restore/oadp-intro.html",
            "category": "Backup & DR",
            "lifecycle": "Platform Aligned"
        },

        # Virtualization
        "Red Hat OpenShift Virtualization": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Run and manage virtual machines alongside containers based on KubeVirt",
            "documentation": "https://docs.redhat.com/en/documentation/openshift_container_platform/4.17/html/virtualization",
            "category": "Virtualization",
            "lifecycle": "Platform Aligned"
        },
        "migration toolkit for virtualization": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Migrate VMs from VMware and other platforms to OpenShift Virtualization",
            "documentation": "https://docs.redhat.com/en/documentation/migration_toolkit_for_virtualization",
            "category": "Virtualization",
            "lifecycle": "Platform Agnostic"
        },

        # Serverless
        "Red Hat OpenShift Serverless": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Serverless computing based on Knative",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_openshift_serverless",
            "category": "Serverless",
            "lifecycle": "Platform Agnostic"
        },

        # Networking
        "SR-IOV network operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages SR-IOV network devices for high-performance networking",
            "documentation": "https://docs.openshift.com/container-platform/4.17/networking/hardware_networks/about-sriov.html",
            "category": "Networking",
            "lifecycle": "Platform Aligned"
        },
        "MetalLB operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Load balancer implementation for bare metal clusters",
            "documentation": "https://docs.openshift.com/container-platform/4.17/networking/metallb/about-metallb.html",
            "category": "Networking",
            "lifecycle": "Platform Aligned"
        },
        "Kubernetes NMState Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages host networking configuration declaratively",
            "documentation": "https://docs.openshift.com/container-platform/4.17/networking/k8s_nmstate/k8s-nmstate-about-the-k8s-nmstate-operator.html",
            "category": "Networking",
            "lifecycle": "Platform Aligned"
        },
        "external DNS operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Synchronizes exposed Kubernetes services with external DNS providers",
            "documentation": "https://docs.openshift.com/container-platform/4.17/networking/external_dns_operator/nw-external-dns-operator.html",
            "category": "Networking",
            "lifecycle": "Platform Agnostic"
        },
        "Ingress Node Firewall Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages firewall rules for ingress traffic at the node level",
            "documentation": "https://docs.openshift.com/container-platform/4.17/networking/ingress-node-firewall-operator.html",
            "category": "Networking",
            "lifecycle": "Platform Aligned"
        },

        # Node Management
        "node feature discovery operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Detects hardware features and labels nodes accordingly",
            "documentation": "https://docs.openshift.com/container-platform/4.17/hardware_enablement/psap-node-feature-discovery-operator.html",
            "category": "Node Management",
            "lifecycle": "Platform Aligned"
        },
        "PTP Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Precision Time Protocol for time synchronization in telco workloads",
            "documentation": "https://docs.openshift.com/container-platform/4.17/networking/using-ptp.html",
            "category": "Node Management",
            "lifecycle": "Platform Aligned"
        },
        "vertical pod autoscaler operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Automatically adjusts CPU and memory requests for pods",
            "documentation": "https://docs.openshift.com/container-platform/4.17/nodes/pods/nodes-pods-vertical-autoscaler.html",
            "category": "Node Management",
            "lifecycle": "Platform Aligned"
        },
        "Kube descheduler": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Evicts pods based on policies to rebalance cluster resources",
            "documentation": "https://docs.openshift.com/container-platform/4.17/nodes/scheduling/nodes-descheduler.html",
            "category": "Node Management",
            "lifecycle": "Platform Agnostic"
        },

        # Multi-cluster Management
        "Red Hat Advanced Cluster Management": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Multi-cluster management and governance for Kubernetes",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_advanced_cluster_management_for_kubernetes",
            "category": "Multi-cluster Management",
            "lifecycle": "Platform Aligned"
        },
        "multicluster engine for Kubernetes": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Cluster lifecycle management engine for ACM",
            "documentation": "https://docs.redhat.com/en/documentation/multicluster_engine_for_kubernetes",
            "category": "Multi-cluster Management",
            "lifecycle": "Platform Aligned"
        },
        "multicluster global hub": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Global management of multiple ACM hubs",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_advanced_cluster_management_for_kubernetes",
            "category": "Multi-cluster Management",
            "lifecycle": "Platform Agnostic"
        },
        "Submariner": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Network connectivity between Kubernetes clusters",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_advanced_cluster_management_for_kubernetes",
            "category": "Multi-cluster Management",
            "lifecycle": "Platform Agnostic"
        },

        # Container Registry
        "Red Hat Quay": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Enterprise container registry with security scanning",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_quay",
            "category": "Registry",
            "lifecycle": "Platform Aligned"
        },
        "Red Hat Quay Container Security": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Container security scanning and vulnerability management",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_quay",
            "category": "Security",
            "lifecycle": "Platform Aligned"
        },
        "Red Hat Quay bridge operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Integrates Quay with OpenShift for builds and deployments",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_quay",
            "category": "Registry",
            "lifecycle": "Platform Aligned"
        },

        # Messaging
        "Red Hat OpenShift Operator for Apache Kafka": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Apache Kafka on Kubernetes using Strimzi",
            "documentation": "https://docs.redhat.com/en/documentation/red_hat_streams_for_apache_kafka",
            "category": "Messaging",
            "lifecycle": "Rolling Stream"
        },

        # Miscellaneous
        "Red Hat Cost Management Metrics Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Collects metrics for cost management and chargeback",
            "documentation": "https://access.redhat.com/documentation/en-us/cost_management_service",
            "category": "Management",
            "lifecycle": "Platform Agnostic"
        },
        "Package Server": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "OLM component that serves operator catalog content",
            "documentation": "https://docs.openshift.com/container-platform/4.17/operators/understanding/olm/olm-understanding-olm.html",
            "category": "Platform",
            "lifecycle": "Platform Aligned"
        },
        "NVIDIA GPU Operator": {
            "source": "certified",
            "support": "NVIDIA Certified for OpenShift",
            "description": "Automates GPU discovery and driver installation",
            "documentation": "https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/",
            "category": "Hardware Enablement",
            "lifecycle": "Community/Certified"
        },
        "cert-manager operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Automates certificate management and renewal",
            "documentation": "https://docs.openshift.com/container-platform/4.17/security/cert_manager_operator/index.html",
            "category": "Security",
            "lifecycle": "Platform Agnostic"
        },
        "kernel module management": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages out-of-tree kernel modules for containerized workloads",
            "documentation": "https://docs.openshift.com/container-platform/4.17/hardware_enablement/kmm-kernel-module-management.html",
            "category": "Hardware Enablement",
            "lifecycle": "Platform Agnostic"
        },
        "ClusterResourceOverride Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Overcommits CPU and memory resources for better utilization",
            "documentation": "https://docs.openshift.com/container-platform/4.17/nodes/clusters/nodes-cluster-overcommit.html",
            "category": "Node Management",
            "lifecycle": "Platform Aligned"
        },
        "Red Hat OpenShift support for Windows": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Run Windows container workloads on OpenShift",
            "documentation": "https://docs.openshift.com/container-platform/4.17/windows_containers/index.html",
            "category": "Platform",
            "lifecycle": "Platform Aligned"
        }
    }
}

def main():
    output_file = Path(__file__).parent.parent / "data" / "reference-data" / "operator_catalog.json"

    with open(output_file, 'w') as f:
        json.dump(OPERATOR_CATALOG, f, indent=2)

    print(f"✅ Updated operator catalog: {output_file}")
    print(f"📦 Total operators: {OPERATOR_CATALOG['metadata']['total_operators']}")

    # Count by category
    categories = {}
    for op_name, op_data in OPERATOR_CATALOG['operators'].items():
        cat = op_data.get('category', 'Uncategorized')
        categories[cat] = categories.get(cat, 0) + 1

    print(f"\n📊 Operators by category:")
    for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        print(f"  {cat}: {count}")

if __name__ == "__main__":
    main()
