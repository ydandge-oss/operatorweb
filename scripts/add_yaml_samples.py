#!/usr/bin/env python3
"""
Add complete YAML samples to disconnected_installation section for all operators
"""
import json
import os

def get_imageset_config_yaml(operator_name, package_name, catalog_image):
    """Generate ImageSetConfiguration YAML for oc-mirror"""
    return f"""kind: ImageSetConfiguration
apiVersion: mirror.openshift.io/v1alpha2
storageConfig:
  registry:
    imageURL: ${{REGISTRY}}/oc-mirror-metadata
    skipTLS: false
mirror:
  platform:
    channels:
      - name: stable-4.14
        type: ocp
  operators:
    - catalog: {catalog_image}
      packages:
        - name: {package_name}
          channels:
            - name: stable
  additionalImages: []
  helm: {{}}"""

def get_icsp_yaml(operator_name):
    """Generate ImageContentSourcePolicy YAML"""
    name_slug = operator_name.lower().replace(' ', '-').replace('.', '')[:50]
    return f"""apiVersion: operator.openshift.io/v1alpha1
kind: ImageContentSourcePolicy
metadata:
  name: {name_slug}-icsp
spec:
  repositoryDigestMirrors:
  - mirrors:
    - ${{REGISTRY}}/redhat-operators
    source: registry.redhat.io/redhat-operators
  - mirrors:
    - ${{REGISTRY}}/certified-operators
    source: registry.redhat.io/certified-operators
  - mirrors:
    - ${{REGISTRY}}/community-operators
    source: registry.redhat.io/community-operators"""

def get_idms_yaml(operator_name):
    """Generate ImageDigestMirrorSet YAML"""
    name_slug = operator_name.lower().replace(' ', '-').replace('.', '')[:50]
    return f"""apiVersion: config.openshift.io/v1
kind: ImageDigestMirrorSet
metadata:
  name: {name_slug}-idms
spec:
  imageDigestMirrors:
  - mirrors:
    - ${{REGISTRY}}/redhat-operators
    source: registry.redhat.io/redhat-operators
    mirrorSourcePolicy: NeverContactSource
  - mirrors:
    - ${{REGISTRY}}/certified-operators
    source: registry.redhat.io/certified-operators
    mirrorSourcePolicy: NeverContactSource
  - mirrors:
    - ${{REGISTRY}}/community-operators
    source: registry.redhat.io/community-operators
    mirrorSourcePolicy: NeverContactSource"""

def get_catalogsource_yaml(catalog_name, display_name, catalog_image):
    """Generate CatalogSource YAML"""
    return f"""apiVersion: operators.coreos.com/v1alpha1
kind: CatalogSource
metadata:
  name: {catalog_name}
  namespace: openshift-marketplace
spec:
  sourceType: grpc
  image: ${{REGISTRY}}/{catalog_image.split('/')[-1]}
  displayName: {display_name}
  publisher: Mirrored Catalog
  updateStrategy:
    registryPoll:
      interval: 30m"""

def get_subscription_yaml(operator_name, package_name, namespace, catalog_source):
    """Generate Subscription YAML"""
    sub_name = package_name.split('/')[-1] if '/' in package_name else package_name
    return f"""apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: {sub_name}
  namespace: {namespace}
spec:
  channel: stable
  name: {package_name}
  source: {catalog_source}
  sourceNamespace: openshift-marketplace
  installPlanApproval: Automatic"""

def determine_package_info(operator_name, operator_data):
    """Determine package name, namespace, and catalog for operator"""
    # Try to extract from existing data
    if 'registry_info' in operator_data.get('disconnected_installation', {}):
        reg_info = operator_data['disconnected_installation']['registry_info']
        package = reg_info.get('operator_package', operator_name.lower().replace(' ', '-'))
        catalog = reg_info.get('catalog_image', 'registry.redhat.io/redhat/redhat-operator-index:v4.14')
    else:
        package = operator_name.lower().replace(' ', '-')
        catalog = 'registry.redhat.io/redhat/redhat-operator-index:v4.14'

    # Determine namespace from installation commands if available
    namespace = 'openshift-operators'
    if 'installation' in operator_data:
        for cmd in operator_data['installation'].get('commands', []):
            if 'namespace' in cmd.get('command', ''):
                # Try to extract namespace
                if 'openshift-logging' in cmd['command']:
                    namespace = 'openshift-logging'
                elif 'openshift-operators-redhat' in cmd['command']:
                    namespace = 'openshift-operators-redhat'
                elif 'openshift-storage' in cmd['command']:
                    namespace = 'openshift-storage'
                break

    return package, namespace, catalog

def add_yaml_samples_to_operators():
    """Add YAML samples to all operators in operator_commands.json"""

    data_path = '../data/reference-data/operator_commands.json'

    with open(data_path, 'r') as f:
        data = json.load(f)

    operators = data.get('operators', {})

    print(f"Adding YAML samples to {len(operators)} operators...")

    for op_name, op_data in operators.items():
        if 'disconnected_installation' not in op_data:
            print(f"  ⚠️  Skipping {op_name} - no disconnected_installation section")
            continue

        # Determine package info
        package_name, namespace, catalog_image = determine_package_info(op_name, op_data)
        catalog_source_name = "mirrored-redhat-operators"
        catalog_display = "Mirrored Red Hat Operators"

        # Add yaml_samples section
        op_data['disconnected_installation']['yaml_samples'] = {
            "imageset_config": get_imageset_config_yaml(op_name, package_name, catalog_image),
            "icsp": get_icsp_yaml(op_name),
            "idms": get_idms_yaml(op_name),
            "catalogsource": get_catalogsource_yaml(catalog_source_name, catalog_display, catalog_image),
            "subscription": get_subscription_yaml(op_name, package_name, namespace, catalog_source_name)
        }

        print(f"  ✓ Added YAML samples to {op_name}")

    # Write back to file
    with open(data_path, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"\n✅ Successfully added YAML samples to all operators!")
    print(f"📁 Updated: {data_path}")

if __name__ == "__main__":
    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    add_yaml_samples_to_operators()
