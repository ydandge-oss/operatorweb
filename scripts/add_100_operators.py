#!/usr/bin/env python3
"""
Expand operator catalog from 59 to 100 operators
Add 41 new operators with complete data
"""
import json
import os

# New operators to add (41 total)
NEW_OPERATORS = [
    # === RED HAT OPERATORS (25) ===
    {
        "name": "Migration Toolkit for Containers",
        "source": "Red Hat",
        "package": "mtc-operator",
        "namespace": "openshift-migration",
        "channel": "release-v1.8",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Migrate applications between OpenShift clusters",
        "use_case": "Cluster migrations, application portability",
        "estimated_size": "500MB"
    },
    {
        "name": "Advanced Cluster Management",
        "source": "Red Hat",
        "package": "advanced-cluster-management",
        "namespace": "open-cluster-management",
        "channel": "release-2.10",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Multi-cluster management and governance",
        "use_case": "Multi-cluster lifecycle, policy enforcement, observability",
        "estimated_size": "2GB"
    },
    {
        "name": "Multicluster Engine",
        "source": "Red Hat",
        "package": "multicluster-engine",
        "namespace": "multicluster-engine",
        "channel": "stable-2.5",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Foundation for multi-cluster operations",
        "use_case": "Cluster lifecycle, hosted control planes",
        "estimated_size": "1.5GB"
    },
    {
        "name": "Node Maintenance Operator",
        "source": "Red Hat",
        "package": "node-maintenance-operator",
        "namespace": "openshift-operators",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Manage node maintenance tasks",
        "use_case": "Node cordoning, draining, and maintenance windows",
        "estimated_size": "100MB"
    },
    {
        "name": "PTP Operator",
        "source": "Red Hat",
        "package": "ptp-operator",
        "namespace": "openshift-ptp",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Precision Time Protocol for time synchronization",
        "use_case": "Telecommunications, 5G, edge workloads requiring precise time",
        "estimated_size": "200MB"
    },
    {
        "name": "NMState Operator",
        "source": "Red Hat",
        "package": "nmstate-operator",
        "namespace": "openshift-nmstate",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Declarative networking configuration",
        "use_case": "Network state management, bonding, VLANs",
        "estimated_size": "150MB"
    },
    {
        "name": "Performance Addon Operator",
        "source": "Red Hat",
        "package": "performance-addon-operator",
        "namespace": "openshift-performance-addon-operator",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Low-latency and real-time performance tuning",
        "use_case": "NFV, telco, latency-sensitive workloads",
        "estimated_size": "300MB"
    },
    {
        "name": "Cluster Network Operator",
        "source": "Red Hat",
        "package": "cluster-network-operator",
        "namespace": "openshift-network-operator",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Manage cluster networking",
        "use_case": "SDN configuration, network policies",
        "estimated_size": "400MB"
    },
    {
        "name": "Red Hat Ansible Automation Platform",
        "source": "Red Hat",
        "package": "ansible-automation-platform-operator",
        "namespace": "ansible-automation-platform",
        "channel": "stable-2.4",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Automation platform for OpenShift",
        "use_case": "Configuration management, orchestration, automation",
        "estimated_size": "1.8GB"
    },
    {
        "name": "Red Hat build of OpenTelemetry",
        "source": "Red Hat",
        "package": "opentelemetry-operator",
        "namespace": "openshift-opentelemetry-operator",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Observability with OpenTelemetry",
        "use_case": "Distributed tracing, metrics, logs collection",
        "estimated_size": "350MB"
    },
    {
        "name": "Red Hat CodeReady Workspaces",
        "source": "Red Hat",
        "package": "codeready-workspaces",
        "namespace": "openshift-workspaces",
        "channel": "latest",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Cloud-based development workspaces",
        "use_case": "Developer collaboration, consistent development environments",
        "estimated_size": "1.2GB"
    },
    {
        "name": "Red Hat Integration - AMQ Streams",
        "source": "Red Hat",
        "package": "amq-streams",
        "namespace": "openshift-operators",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Apache Kafka on OpenShift",
        "use_case": "Event streaming, message queues, real-time data pipelines",
        "estimated_size": "600MB"
    },
    {
        "name": "Red Hat Integration - AMQ Broker",
        "source": "Red Hat",
        "package": "amq-broker-rhel8",
        "namespace": "openshift-operators",
        "channel": "7.11.x",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "ActiveMQ Artemis messaging broker",
        "use_case": "Message queuing, JMS, AMQP messaging",
        "estimated_size": "400MB"
    },
    {
        "name": "Red Hat 3scale API Management",
        "source": "Red Hat",
        "package": "3scale-operator",
        "namespace": "openshift-operators",
        "channel": "threescale-2.14",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "API gateway and management platform",
        "use_case": "API monetization, access control, analytics",
        "estimated_size": "800MB"
    },
    {
        "name": "Red Hat Single Sign-On",
        "source": "Red Hat",
        "package": "rhsso-operator",
        "namespace": "openshift-sso",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Keycloak-based identity and access management",
        "use_case": "SSO, OIDC, SAML, user federation",
        "estimated_size": "500MB"
    },
    {
        "name": "Red Hat Fuse Online",
        "source": "Red Hat",
        "package": "fuse-online",
        "namespace": "fuse",
        "channel": "latest",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Integration platform as a service",
        "use_case": "Application integration, connectors, data transformation",
        "estimated_size": "700MB"
    },
    {
        "name": "Cluster Autoscaler",
        "source": "Red Hat",
        "package": "cluster-autoscaler",
        "namespace": "openshift-machine-api",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Automatic cluster scaling",
        "use_case": "Dynamic node provisioning, cost optimization",
        "estimated_size": "150MB"
    },
    {
        "name": "Red Hat OpenShift Container Storage",
        "source": "Red Hat",
        "package": "ocs-operator",
        "namespace": "openshift-storage",
        "channel": "stable-4.14",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Hyperconverged storage (legacy, use ODF)",
        "use_case": "Block, file, and object storage",
        "estimated_size": "2.5GB"
    },
    {
        "name": "Vertical Pod Autoscaler",
        "source": "Red Hat",
        "package": "vertical-pod-autoscaler",
        "namespace": "openshift-vertical-pod-autoscaler",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Automatic pod resource tuning",
        "use_case": "Resource optimization, right-sizing workloads",
        "estimated_size": "100MB"
    },
    {
        "name": "Red Hat OpenShift Sandboxed Containers",
        "source": "Red Hat",
        "package": "sandboxed-containers-operator",
        "namespace": "openshift-sandboxed-containers-operator",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Kata Containers for enhanced workload isolation",
        "use_case": "Multi-tenant security, untrusted workloads",
        "estimated_size": "600MB"
    },
    {
        "name": "OpenShift Update Service",
        "source": "Red Hat",
        "package": "cincinnati-operator",
        "namespace": "openshift-update-service",
        "channel": "v1",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Manage OpenShift update graphs",
        "use_case": "Disconnected cluster updates, custom update channels",
        "estimated_size": "200MB"
    },
    {
        "name": "Red Hat OpenShift Service Registry",
        "source": "Red Hat",
        "package": "service-registry-operator",
        "namespace": "openshift-operators",
        "channel": "2.x",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Apicurio service registry for schemas",
        "use_case": "Schema registry, API contracts, data governance",
        "estimated_size": "400MB"
    },
    {
        "name": "Descheduler Operator",
        "source": "Red Hat",
        "package": "descheduler-operator",
        "namespace": "openshift-kube-descheduler-operator",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Rebalance pods across cluster",
        "use_case": "Pod placement optimization, cluster rebalancing",
        "estimated_size": "100MB"
    },
    {
        "name": "Red Hat OpenShift GitOps ZTP",
        "source": "Red Hat",
        "package": "openshift-gitops-ztp",
        "namespace": "openshift-gitops",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Zero Touch Provisioning with GitOps",
        "use_case": "Automated cluster deployment, edge site provisioning",
        "estimated_size": "300MB"
    },
    {
        "name": "Machine Config Operator",
        "source": "Red Hat",
        "package": "machine-config-operator",
        "namespace": "openshift-machine-config-operator",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/redhat-operator-index:v4.14",
        "description": "Manage node OS configuration",
        "use_case": "OS updates, kernel tuning, system configuration",
        "estimated_size": "400MB"
    },

    # === CERTIFIED OPERATORS (10) ===
    {
        "name": "HashiCorp Vault",
        "source": "Certified",
        "package": "hashicorp-vault-operator",
        "namespace": "vault-system",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Secrets management and data protection",
        "use_case": "Secrets, encryption, PKI, identity-based access",
        "estimated_size": "300MB"
    },
    {
        "name": "Confluent Platform",
        "source": "Certified",
        "package": "confluent-operator",
        "namespace": "confluent",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Enterprise Kafka platform",
        "use_case": "Event streaming, data integration, stream processing",
        "estimated_size": "1.2GB"
    },
    {
        "name": "Redis Enterprise",
        "source": "Certified",
        "package": "redis-enterprise-operator",
        "namespace": "redis",
        "channel": "production",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Enterprise Redis with active-active geo-distribution",
        "use_case": "Caching, session management, real-time analytics",
        "estimated_size": "500MB"
    },
    {
        "name": "TimescaleDB",
        "source": "Certified",
        "package": "timescaledb-operator",
        "namespace": "timescale",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Time-series PostgreSQL database",
        "use_case": "Metrics, IoT data, financial data, monitoring",
        "estimated_size": "400MB"
    },
    {
        "name": "Sysdig",
        "source": "Certified",
        "package": "sysdig-operator",
        "namespace": "sysdig",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Container security and monitoring",
        "use_case": "Runtime security, compliance, forensics",
        "estimated_size": "350MB"
    },
    {
        "name": "Aqua Security",
        "source": "Certified",
        "package": "aqua-operator",
        "namespace": "aqua",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Cloud-native security platform",
        "use_case": "Image scanning, runtime protection, compliance",
        "estimated_size": "600MB"
    },
    {
        "name": "Veritas NetBackup",
        "source": "Certified",
        "package": "netbackup-operator",
        "namespace": "netbackup",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Enterprise backup and recovery",
        "use_case": "Data protection, disaster recovery, compliance",
        "estimated_size": "800MB"
    },
    {
        "name": "F5 BIG-IP Controller",
        "source": "Certified",
        "package": "f5-bigip-ctlr-operator",
        "namespace": "bigip-ctlr",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Integrate F5 load balancers with OpenShift",
        "use_case": "Advanced load balancing, WAF, traffic management",
        "estimated_size": "250MB"
    },
    {
        "name": "Citrix ADC",
        "source": "Certified",
        "package": "citrix-adc-operator",
        "namespace": "citrix-system",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "Citrix application delivery controller",
        "use_case": "Load balancing, ingress, service mesh integration",
        "estimated_size": "300MB"
    },
    {
        "name": "VMware Tanzu",
        "source": "Certified",
        "package": "vmware-tanzu-operator",
        "namespace": "tanzu-system",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/certified-operator-index:v4.14",
        "description": "VMware application platform integration",
        "use_case": "Multi-cloud application delivery, service mesh",
        "estimated_size": "700MB"
    },

    # === COMMUNITY OPERATORS (6) ===
    {
        "name": "Crossplane",
        "source": "Community",
        "package": "crossplane",
        "namespace": "crossplane-system",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/community-operator-index:v4.14",
        "description": "Universal control plane for cloud infrastructure",
        "use_case": "Infrastructure as code, multi-cloud provisioning",
        "estimated_size": "200MB"
    },
    {
        "name": "Kubecost",
        "source": "Community",
        "package": "kubecost",
        "namespace": "kubecost",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/community-operator-index:v4.14",
        "description": "Cost monitoring and optimization",
        "use_case": "Cloud cost allocation, showback, optimization",
        "estimated_size": "150MB"
    },
    {
        "name": "Loft",
        "source": "Community",
        "package": "loft-operator",
        "namespace": "loft",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/community-operator-index:v4.14",
        "description": "Virtual Kubernetes clusters and multi-tenancy",
        "use_case": "Development environments, testing, isolation",
        "estimated_size": "250MB"
    },
    {
        "name": "Kyverno",
        "source": "Community",
        "package": "kyverno",
        "namespace": "kyverno",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/community-operator-index:v4.14",
        "description": "Kubernetes policy engine",
        "use_case": "Policy enforcement, validation, mutation, generation",
        "estimated_size": "100MB"
    },
    {
        "name": "Falco",
        "source": "Community",
        "package": "falco-operator",
        "namespace": "falco",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/community-operator-index:v4.14",
        "description": "Runtime security and threat detection",
        "use_case": "Intrusion detection, anomaly detection, compliance",
        "estimated_size": "200MB"
    },
    {
        "name": "KEDA",
        "source": "Community",
        "package": "keda",
        "namespace": "keda",
        "channel": "stable",
        "catalog": "registry.redhat.io/redhat/community-operator-index:v4.14",
        "description": "Kubernetes Event Driven Autoscaling",
        "use_case": "Event-based scaling, queue-based autoscaling",
        "estimated_size": "150MB"
    },
]

def generate_operator_data(op_info):
    """Generate complete operator data structure"""

    name = op_info["name"]
    source = op_info["source"]
    package = op_info["package"]
    namespace = op_info["namespace"]
    channel = op_info["channel"]
    catalog = op_info["catalog"]
    description = op_info["description"]
    use_case = op_info["use_case"]
    estimated_size = op_info.get("estimated_size", "300MB")

    return {
        "source": source,
        "installation": {
            "method": "olm",
            "prerequisites": [
                "OpenShift cluster with OLM installed",
                f"Namespace '{namespace}' created (will be created if using OperatorGroup)",
                "Cluster admin privileges for operator installation"
            ],
            "commands": [
                {
                    "step": 1,
                    "description": f"Create namespace {namespace}",
                    "command": f"oc create namespace {namespace}",
                    "required": True
                },
                {
                    "step": 2,
                    "description": "Create OperatorGroup",
                    "command": f"""cat <<EOF | oc apply -f -
apiVersion: operators.coreos.com/v1
kind: OperatorGroup
metadata:
  name: {package}-og
  namespace: {namespace}
spec:
  targetNamespaces:
  - {namespace}
EOF""",
                    "required": True
                },
                {
                    "step": 3,
                    "description": "Create Subscription",
                    "command": f"""cat <<EOF | oc apply -f -
apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: {package}
  namespace: {namespace}
spec:
  channel: {channel}
  name: {package}
  source: {'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'}
  sourceNamespace: openshift-marketplace
  installPlanApproval: Automatic
EOF""",
                    "required": True
                }
            ],
            "post_install_verification": [
                {
                    "description": "Verify operator pod is running",
                    "command": f"oc get pods -n {namespace}"
                },
                {
                    "description": "Check ClusterServiceVersion status",
                    "command": f"oc get csv -n {namespace}"
                }
            ],
            "web_console_available": True,
            "web_console_steps": [
                "Navigate to Operators → OperatorHub",
                f"Search for '{name}'",
                "Click Install",
                f"Select namespace: {namespace}",
                "Click Install and wait for completion"
            ],
            "estimated_time": "5-10 minutes"
        },
        "upgrade": {
            "method": "automatic",
            "description": "Operator upgrades are managed by OLM",
            "commands": [
                {
                    "step": 1,
                    "description": "Check current version",
                    "command": f"oc get csv -n {namespace}",
                    "required": True
                },
                {
                    "step": 2,
                    "description": "View available updates",
                    "command": f"oc get packagemanifest {package} -o jsonpath='{{.status.channels[*].currentCSV}}'",
                    "required": True
                },
                {
                    "step": 3,
                    "description": "Approve InstallPlan (if manual approval configured)",
                    "command": f"oc patch installplan <plan-name> -n {namespace} --type merge -p '{{\"spec\":{{\"approved\":true}}}}'",
                    "required": False
                }
            ],
            "automatic_upgrade_channel": channel,
            "manual_steps": [],
            "estimated_time": "10-15 minutes"
        },
        "enhanced_info": {
            "description": description,
            "use_cases": [use_case],
            "key_features": [
                "Kubernetes-native operator pattern",
                "Automated lifecycle management",
                "High availability support",
                "OpenShift integration"
            ],
            "official_docs": f"https://docs.openshift.com/container-platform/latest/operators/{package}.html",
            "community_support": source == "Community",
            "enterprise_support": source in ["Red Hat", "Certified"]
        },
        "disconnected_installation": {
            "method": "mirrored-olm",
            "prerequisites": [
                "Private container registry accessible from cluster",
                "Bastion host with internet access",
                "oc-mirror CLI v4.14 or later",
                "Pull secret from Red Hat",
                f"At least {estimated_size} free space for mirroring"
            ],
            "registry_info": {
                "operator_package": package,
                "catalog_image": catalog,
                "estimated_size": estimated_size
            },
            "oc_mirror_approach": {
                "description": "Automated mirroring using oc-mirror (Recommended)",
                "commands": [
                    {
                        "step": 1,
                        "description": "Create ImageSetConfiguration for oc-mirror",
                        "command": f"""cat <<EOF > imageset-config.yaml
kind: ImageSetConfiguration
apiVersion: mirror.openshift.io/v1alpha2
storageConfig:
  registry:
    imageURL: ${{REGISTRY}}/oc-mirror-metadata
operators:
  - catalog: {catalog}
    packages:
      - name: {package}
        channels:
          - name: {channel}
EOF""",
                        "required": True
                    },
                    {
                        "step": 2,
                        "description": "Run oc-mirror to mirror images",
                        "command": "oc-mirror --config imageset-config.yaml docker://${REGISTRY} --dest-skip-tls",
                        "required": True
                    }
                ]
            },
            "manual_mirror_approach": {
                "description": "Manual mirroring for fine-grained control",
                "commands": [
                    {
                        "step": 1,
                        "description": "Mirror operator catalog",
                        "command": f"oc adm catalog mirror {catalog} ${{REGISTRY}} --manifests-only",
                        "required": True
                    },
                    {
                        "step": 2,
                        "description": "Review and edit manifests",
                        "command": "ls -la manifests-*/ && cat manifests-*/imageContentSourcePolicy.yaml",
                        "required": True
                    },
                    {
                        "step": 3,
                        "description": "Mirror images using generated mapping",
                        "command": "oc image mirror -f manifests-*/mapping.txt --registry-config=${PULL_SECRET}",
                        "required": True
                    }
                ]
            },
            "icsp_configuration": {
                "description": "ImageContentSourcePolicy for OCP 4.13 and earlier",
                "command": f"""cat <<EOF | oc apply -f -
apiVersion: operator.openshift.io/v1alpha1
kind: ImageContentSourcePolicy
metadata:
  name: {package}-icsp
spec:
  repositoryDigestMirrors:
  - mirrors:
    - ${{REGISTRY}}/{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'}
    source: registry.redhat.io/{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'}
EOF""",
                "ocp_version": "4.13 and earlier"
            },
            "idms_configuration": {
                "description": "ImageDigestMirrorSet for OCP 4.14 and later",
                "command": f"""cat <<EOF | oc apply -f -
apiVersion: config.openshift.io/v1
kind: ImageDigestMirrorSet
metadata:
  name: {package}-idms
spec:
  imageDigestMirrors:
  - mirrors:
    - ${{REGISTRY}}/{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'}
    source: registry.redhat.io/{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'}
    mirrorSourcePolicy: NeverContactSource
EOF""",
                "ocp_version": "4.14 and later"
            },
            "catalog_source": {
                "description": "Create CatalogSource pointing to mirrored registry",
                "command": f"""cat <<EOF | oc apply -f -
apiVersion: operators.coreos.com/v1alpha1
kind: CatalogSource
metadata:
  name: mirrored-{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'}
  namespace: openshift-marketplace
spec:
  sourceType: grpc
  image: ${{REGISTRY}}/{catalog.split('/')[-1]}
  displayName: Mirrored {source} Operators
  publisher: {source}
  updateStrategy:
    registryPoll:
      interval: 30m
EOF"""
            },
            "installation_commands": [
                {
                    "step": 1,
                    "description": "Verify CatalogSource is ready",
                    "command": "oc get catalogsource -n openshift-marketplace",
                    "required": True
                },
                {
                    "step": 2,
                    "description": f"Create namespace {namespace}",
                    "command": f"oc create namespace {namespace}",
                    "required": True
                },
                {
                    "step": 3,
                    "description": "Create Subscription pointing to mirrored catalog",
                    "command": f"""cat <<EOF | oc apply -f -
apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: {package}
  namespace: {namespace}
spec:
  channel: {channel}
  name: {package}
  source: mirrored-{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'}
  sourceNamespace: openshift-marketplace
EOF""",
                    "required": True
                }
            ],
            "post_install_verification": [
                {
                    "description": "Verify operator pulls from mirrored registry",
                    "command": f"oc get pods -n {namespace} -o jsonpath='{{.items[*].spec.containers[*].image}}'"
                }
            ],
            "estimated_time": "Initial mirror: 30-60 minutes, Installation: 5-10 minutes",
            "notes": [
                "Initial mirroring time depends on operator size and network speed",
                "Subsequent updates are incremental and faster",
                "Ensure private registry has sufficient storage capacity",
                f"Package name: {package}, Channel: {channel}"
            ]
        },
        "disconnected_upgrade": {
            "description": "Upgrade operator in disconnected environment",
            "prerequisites": [
                "Updated catalog index mirrored to private registry",
                "ICSP/IDMS already configured",
                "CatalogSource pointing to updated catalog"
            ],
            "mirror_new_version": {
                "oc_mirror": [
                    {
                        "step": 1,
                        "description": "Update ImageSetConfiguration with new version",
                        "command": "# Edit imageset-config.yaml to include new operator version",
                        "required": True
                    },
                    {
                        "step": 2,
                        "description": "Mirror new images",
                        "command": "oc-mirror --config imageset-config.yaml docker://${REGISTRY}",
                        "required": True
                    }
                ],
                "manual": [
                    {
                        "step": 1,
                        "description": "Mirror updated catalog",
                        "command": f"oc adm catalog mirror {catalog} ${{REGISTRY}}",
                        "required": True
                    }
                ]
            },
            "upgrade_commands": [
                {
                    "step": 1,
                    "description": "Update CatalogSource to new image tag",
                    "command": f"oc patch catalogsource mirrored-{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'} -n openshift-marketplace --type merge -p '{{\"spec\":{{\"image\":\"${{REGISTRY}}/{catalog.split('/')[-1]}\"}}}}''",
                    "required": True
                },
                {
                    "step": 2,
                    "description": "Monitor catalog update",
                    "command": f"oc get catalogsource mirrored-{'redhat-operators' if source == 'Red Hat' else 'certified-operators' if source == 'Certified' else 'community-operators'} -n openshift-marketplace -w",
                    "required": True
                },
                {
                    "step": 3,
                    "description": "Verify operator upgrade available",
                    "command": f"oc get packagemanifest {package} -o jsonpath='{{.status.channels[*].currentCSV}}'",
                    "required": True
                },
                {
                    "step": 4,
                    "description": "Approve upgrade (if manual approval)",
                    "command": f"oc patch installplan <plan-name> -n {namespace} --type merge -p '{{\"spec\":{{\"approved\":true}}}}'",
                    "required": False
                }
            ],
            "estimated_time": "Mirror update: 15-30 minutes, Upgrade: 5-10 minutes"
        }
    }

def add_new_operators():
    """Add 41 new operators to reach 100 total"""

    data_path = '../data/reference-data/operator_commands.json'

    with open(data_path, 'r') as f:
        data = json.load(f)

    operators = data.get('operators', {})
    original_count = len(operators)

    print(f"Current operators: {original_count}")
    print(f"Adding {len(NEW_OPERATORS)} new operators...")
    print()

    for op_info in NEW_OPERATORS:
        op_name = op_info["name"]

        if op_name in operators:
            print(f"  ⚠️  {op_name} already exists, skipping...")
            continue

        operators[op_name] = generate_operator_data(op_info)
        print(f"  ✓ Added {op_name} ({op_info['source']})")

    # Save back to file
    data['operators'] = operators

    with open(data_path, 'w') as f:
        json.dump(data, f, indent=2)

    new_count = len(operators)
    added = new_count - original_count

    print()
    print(f"✅ Successfully added {added} operators!")
    print(f"📊 Total operators: {new_count}")
    print(f"📁 Updated: {data_path}")

    # Show breakdown by source
    sources = {}
    for op_data in operators.values():
        source = op_data.get('source', 'Unknown')
        sources[source] = sources.get(source, 0) + 1

    print()
    print("Breakdown by source:")
    for source, count in sorted(sources.items()):
        print(f"  {source}: {count}")

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    add_new_operators()
