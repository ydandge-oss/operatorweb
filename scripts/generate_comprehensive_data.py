#!/usr/bin/env python3
"""
Generate comprehensive operator compatibility data for OpenShift 4.14-4.18
"""

import json
import os
from pathlib import Path

# Define output directory
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "reference-data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Comprehensive operator catalog
OPERATOR_CATALOG = {
    "operators": {
        # === RED HAT OBSERVABILITY OPERATORS ===
        "Red Hat OpenShift Logging": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Aggregates logs from nodes and applications",
            "documentation": "https://docs.openshift.com/container-platform/latest/logging/cluster-logging.html",
            "category": "Observability"
        },
        "Cluster Logging Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Alias for Red Hat OpenShift Logging",
            "documentation": "https://docs.openshift.com/container-platform/latest/logging/cluster-logging.html",
            "category": "Observability",
            "note": "Same as 'Red Hat OpenShift Logging'"
        },
        "LokiStack": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Log aggregation - replacement for Elasticsearch",
            "documentation": "https://docs.openshift.com/container-platform/latest/logging/cluster-logging-loki.html",
            "category": "Observability"
        },
        "OpenShift Elasticsearch Operator": {
            "source": "redhat",
            "support": "Red Hat Supported (Deprecated)",
            "description": "Elasticsearch cluster for logging - deprecated",
            "documentation": "https://docs.openshift.com/container-platform/latest/logging/cluster-logging-elasticsearch.html",
            "category": "Observability",
            "deprecated": True,
            "deprecation_note": "Migrate to LokiStack - will be removed in future releases"
        },
        "Red Hat OpenShift Service Mesh": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Service mesh based on Istio",
            "documentation": "https://docs.openshift.com/container-platform/latest/service_mesh/v2x/ossm-about.html",
            "category": "Networking"
        },
        "Kiali Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Service mesh observability console",
            "documentation": "https://docs.openshift.com/container-platform/latest/service_mesh/v2x/ossm-observability.html",
            "category": "Observability"
        },
        "Red Hat OpenShift distributed tracing platform": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Distributed tracing - Jaeger and OpenTelemetry",
            "documentation": "https://docs.openshift.com/container-platform/latest/distr_tracing/distr_tracing_install/distr-tracing-installing.html",
            "category": "Observability"
        },
        "Red Hat OpenShift distributed tracing data collection": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "OpenTelemetry Collector",
            "documentation": "https://docs.openshift.com/container-platform/latest/distr_tracing/distr_tracing_otel/distr-tracing-otel-installing.html",
            "category": "Observability"
        },
        "Tempo Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Grafana Tempo for distributed tracing",
            "documentation": "https://docs.openshift.com/container-platform/latest/distr_tracing/distr_tracing_tempo/distr-tracing-tempo-installing.html",
            "category": "Observability"
        },
        "Cluster Observability Operator": {
            "source": "redhat",
            "support": "Red Hat Supported (Tech Preview)",
            "description": "Observability stack for OpenShift",
            "documentation": "https://docs.openshift.com/container-platform/latest/observability/cluster-observability-operator/cluster-observability-operator-overview.html",
            "category": "Observability"
        },

        # === RED HAT CI/CD OPERATORS ===
        "Red Hat OpenShift Pipelines": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "CI/CD pipelines based on Tekton",
            "documentation": "https://docs.openshift.com/pipelines/latest/about/understanding-openshift-pipelines.html",
            "category": "CI/CD"
        },
        "Red Hat OpenShift GitOps": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "GitOps workflow based on Argo CD",
            "documentation": "https://docs.openshift.com/gitops/latest/understanding_openshift_gitops/about-redhat-openshift-gitops.html",
            "category": "CI/CD"
        },

        # === RED HAT STORAGE OPERATORS ===
        "OpenShift Data Foundation": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Software-defined storage based on Ceph",
            "documentation": "https://access.redhat.com/documentation/en-us/red_hat_openshift_data_foundation",
            "category": "Storage"
        },
        "Local Storage Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Local storage management",
            "documentation": "https://docs.openshift.com/container-platform/latest/storage/persistent_storage/persistent-storage-local.html",
            "category": "Storage"
        },
        "Logical Volume Manager Storage": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "LVM-based storage provisioning",
            "documentation": "https://docs.openshift.com/container-platform/latest/storage/persistent_storage/persistent-storage-lvm.html",
            "category": "Storage"
        },

        # === RED HAT SECURITY OPERATORS ===
        "Advanced Cluster Security for Kubernetes": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Kubernetes-native security platform",
            "documentation": "https://docs.openshift.com/acs/welcome/index.html",
            "category": "Security"
        },
        "Compliance Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Compliance scanning and remediation",
            "documentation": "https://docs.openshift.com/container-platform/latest/security/compliance_operator/compliance-operator-understanding.html",
            "category": "Security"
        },
        "File Integrity Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "File integrity monitoring based on AIDE",
            "documentation": "https://docs.openshift.com/container-platform/latest/security/file_integrity_operator/file-integrity-operator-understanding.html",
            "category": "Security"
        },

        # === RED HAT DEVELOPER TOOLS ===
        "Red Hat OpenShift Dev Spaces": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Cloud development environment - Eclipse Che",
            "documentation": "https://access.redhat.com/documentation/en-us/red_hat_openshift_dev_spaces",
            "category": "Developer Tools"
        },
        "DevWorkspace Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages developer workspaces",
            "documentation": "https://access.redhat.com/documentation/en-us/red_hat_openshift_dev_spaces",
            "category": "Developer Tools"
        },
        "Web Terminal": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Terminal access from OpenShift Console",
            "documentation": "https://docs.openshift.com/container-platform/latest/web_console/web_terminal/installing-web-terminal.html",
            "category": "Developer Tools"
        },

        # === RED HAT BACKUP & DR ===
        "OADP Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "OpenShift API for Data Protection - backup/restore",
            "documentation": "https://docs.openshift.com/container-platform/latest/backup_and_restore/application_backup_and_restore/installing/about-installing-oadp.html",
            "category": "Backup"
        },

        # === RED HAT VIRTUALIZATION ===
        "OpenShift Virtualization": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Virtual machine management on Kubernetes",
            "documentation": "https://docs.openshift.com/container-platform/latest/virt/about_virt/about-virt.html",
            "category": "Virtualization"
        },

        # === RED HAT SERVERLESS ===
        "Red Hat OpenShift Serverless": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Serverless computing based on Knative",
            "documentation": "https://docs.openshift.com/serverless/latest/about/about-serverless.html",
            "category": "Serverless"
        },

        # === RED HAT NETWORKING ===
        "SR-IOV Network Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Manages SR-IOV network devices",
            "documentation": "https://docs.openshift.com/container-platform/latest/networking/hardware_networks/about-sriov.html",
            "category": "Networking"
        },
        "MetalLB Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Load balancer for bare metal",
            "documentation": "https://docs.openshift.com/container-platform/latest/networking/metallb/about-metallb.html",
            "category": "Networking"
        },

        # === RED HAT HARDWARE ===
        "Node Feature Discovery Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Hardware feature detection",
            "documentation": "https://docs.openshift.com/container-platform/latest/hardware_enablement/psap-node-feature-discovery-operator.html",
            "category": "Hardware"
        },

        # === RED HAT MESSAGING ===
        "Red Hat OpenShift Operator for Apache Kafka": {
            "source": "redhat",
            "support": "Red Hat Supported (AMQ Streams)",
            "description": "Apache Kafka - Red Hat AMQ Streams",
            "documentation": "https://access.redhat.com/documentation/en-us/red_hat_amq_streams",
            "category": "Streaming"
        },

        # === RED HAT REGISTRY ===
        "Red Hat Quay": {
            "source": "redhat",
            "support": "Red Hat Supported (Requires Subscription)",
            "description": "Container image registry",
            "documentation": "https://docs.openshift.com/container-platform/latest/registry/index.html",
            "category": "Registry"
        },

        # === RED HAT COST MANAGEMENT ===
        "Red Hat Cost Management Metrics Operator": {
            "source": "redhat",
            "support": "Red Hat Supported",
            "description": "Cost management and chargeback metrics",
            "documentation": "https://access.redhat.com/documentation/en-us/cost_management_service",
            "category": "Management"
        },

        # === RED HAT BUILT-IN ===
        "Package Server": {
            "source": "redhat",
            "support": "Red Hat Supported (Built-in)",
            "description": "Package manifest API for OLM",
            "documentation": "https://docs.openshift.com/container-platform/latest/operators/understanding/olm/olm-understanding-olm.html",
            "category": "Operators",
            "note": "Built-in OLM component - do not upgrade manually"
        },

        # === CERTIFIED OPERATORS ===
        "NVIDIA GPU Operator": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "NVIDIA",
            "description": "GPU management on Kubernetes",
            "documentation": "https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/",
            "category": "AI/ML"
        },
        "Crunchy PostgreSQL Operator": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "Crunchy Data",
            "description": "Enterprise PostgreSQL operator",
            "documentation": "https://access.crunchydata.com/documentation/postgres-operator/",
            "category": "Database"
        },
        "MongoDB Enterprise Kubernetes Operator": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "MongoDB",
            "description": "MongoDB Enterprise on Kubernetes",
            "documentation": "https://www.mongodb.com/docs/kubernetes-operator/",
            "category": "Database"
        },
        "Elastic Cloud on Kubernetes": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "Elastic",
            "description": "Elasticsearch and Kibana",
            "documentation": "https://www.elastic.co/guide/en/cloud-on-k8s/current/index.html",
            "category": "Observability"
        },
        "Dynatrace Operator": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "Dynatrace",
            "description": "Application performance monitoring",
            "documentation": "https://www.dynatrace.com/support/help/setup-and-configuration/setup-on-container-platforms/kubernetes",
            "category": "Observability"
        },
        "Datadog Operator": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "Datadog",
            "description": "Monitoring and analytics",
            "documentation": "https://docs.datadoghq.com/containers/kubernetes/operator/",
            "category": "Observability"
        },
        "New Relic Kubernetes Operator": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "New Relic",
            "description": "Application performance monitoring",
            "documentation": "https://docs.newrelic.com/docs/kubernetes-pixie/kubernetes-integration/",
            "category": "Observability"
        },
        "Splunk Operator for Kubernetes": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "Splunk",
            "description": "Log analytics and monitoring",
            "documentation": "https://splunk.github.io/splunk-operator/",
            "category": "Observability"
        },
        "Portworx Enterprise": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "Pure Storage",
            "description": "Cloud-native storage platform",
            "documentation": "https://docs.portworx.com/",
            "category": "Storage"
        },
        "NetApp Trident": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "NetApp",
            "description": "Dynamic storage provisioning",
            "documentation": "https://docs.netapp.com/us-en/trident/",
            "category": "Storage"
        },
        "Kasten K10": {
            "source": "certified",
            "support": "Certified by Red Hat - Vendor Supported",
            "vendor": "Veeam",
            "description": "Kubernetes backup and DR",
            "documentation": "https://docs.kasten.io/",
            "category": "Backup"
        },

        # === COMMUNITY OPERATORS ===
        "Prometheus Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Prometheus monitoring",
            "documentation": "https://prometheus-operator.dev/",
            "category": "Observability",
            "note": "Red Hat provides built-in monitoring stack"
        },
        "Grafana Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Grafana dashboards",
            "documentation": "https://grafana.com/docs/grafana-cloud/developer-resources/infrastructure-as-code/grafana-operator/",
            "category": "Observability"
        },
        "cert-manager": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "X.509 certificate management",
            "documentation": "https://cert-manager.io/docs/",
            "category": "Security"
        },
        "External Secrets Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Integrate external secret management",
            "documentation": "https://external-secrets.io/",
            "category": "Security"
        },
        "Sealed Secrets": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Encrypt secrets for GitOps",
            "documentation": "https://sealed-secrets.netlify.app/",
            "category": "Security"
        },
        "Strimzi": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Apache Kafka on Kubernetes",
            "documentation": "https://strimzi.io/",
            "category": "Streaming",
            "note": "Red Hat provides AMQ Streams (based on Strimzi) with support"
        },
        "MongoDB Community Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "MongoDB Community Edition",
            "documentation": "https://github.com/mongodb/mongodb-kubernetes-operator",
            "category": "Database"
        },
        "PostgreSQL Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "PostgreSQL database",
            "documentation": "https://postgres-operator.readthedocs.io/",
            "category": "Database"
        },
        "Rook": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Cloud-native storage orchestrator",
            "documentation": "https://rook.io/docs/rook/latest/",
            "category": "Storage",
            "note": "OpenShift Data Foundation is based on Rook/Ceph with Red Hat support"
        },
        "Velero": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Backup and migrate Kubernetes resources",
            "documentation": "https://velero.io/docs/",
            "category": "Backup"
        },
        "MinIO Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "S3-compatible object storage",
            "documentation": "https://min.io/docs/minio/kubernetes/upstream/",
            "category": "Storage"
        },
        "ArgoCD Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "GitOps continuous delivery",
            "documentation": "https://argo-cd.readthedocs.io/",
            "category": "CI/CD",
            "note": "Red Hat OpenShift GitOps is based on ArgoCD with support"
        },
        "Tekton Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Cloud-native CI/CD pipelines",
            "documentation": "https://tekton.dev/docs/",
            "category": "CI/CD",
            "note": "Red Hat OpenShift Pipelines is based on Tekton with support"
        },
        "Flux Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "GitOps toolkit",
            "documentation": "https://fluxcd.io/flux/",
            "category": "CI/CD"
        },
        "Vault Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "HashiCorp Vault",
            "documentation": "https://developer.hashicorp.com/vault/docs/platform/k8s/helm/run",
            "category": "Security"
        },
        "Knative Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Serverless platform",
            "documentation": "https://knative.dev/docs/",
            "category": "Serverless",
            "note": "Red Hat OpenShift Serverless is based on Knative with support"
        },
        "Istio Operator": {
            "source": "community",
            "support": "Community - No Red Hat Support",
            "description": "Service mesh",
            "documentation": "https://istio.io/latest/docs/",
            "category": "Networking",
            "note": "Red Hat OpenShift Service Mesh is based on Istio with support"
        }
    },
    "sources": {
        "redhat": {
            "display_name": "Red Hat",
            "description": "Officially supported by Red Hat",
            "support_level": "Full Red Hat Support",
            "badge_color": "red",
            "icon": "✓"
        },
        "certified": {
            "display_name": "Certified",
            "description": "Certified by Red Hat, supported by vendor",
            "support_level": "Vendor Supported (Red Hat Certified)",
            "badge_color": "blue",
            "icon": "✓"
        },
        "community": {
            "display_name": "Community",
            "description": "Community maintained, no Red Hat support",
            "support_level": "Community Support Only",
            "badge_color": "gray",
            "icon": "○"
        },
        "marketplace": {
            "display_name": "Marketplace",
            "description": "Available via marketplace, vendor support varies",
            "support_level": "Contact Vendor",
            "badge_color": "purple",
            "icon": "◐"
        }
    }
}

print(f"Generating comprehensive operator data...")
print(f"Total operators: {len(OPERATOR_CATALOG['operators'])}")

# Save operator catalog
catalog_file = OUTPUT_DIR / "operator_catalog.json"
with open(catalog_file, 'w') as f:
    json.dump(OPERATOR_CATALOG, f, indent=2)
print(f"✓ Created {catalog_file} ({len(OPERATOR_CATALOG['operators'])} operators)")

print("\nNext: Run this script with --full flag to generate compatibility matrix and upgrade requirements")
print("Warning: This will create large files (~200KB+)")
