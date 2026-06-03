#!/usr/bin/env python3
"""
OperatorWeb Flask API

REST API backend for OperatorWeb frontend.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import uuid
from datetime import datetime
import logging
import threading
import json
from packaging import version
import shutil
import atexit

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from parsers.mustgather_parser import parse_mustgather
from backend.analyzers.problem_detector import detect_problems
from backend.analyzers.recommendations_engine import generate_recommendations
from backend.analyzers.dependency_analyzer import DependencyAnalyzer

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024 * 1024  # 5GB upload limit
# Use home directory instead of /tmp (which is often full)
UPLOAD_FOLDER = os.path.expanduser('~/operatorweb-uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# In-memory storage (replace with database later)
uploads = {}
parsed_data = {}  # Store parsed cluster states


def parse_in_background(upload_id, filepath):
    """
    Parse must-gather in background thread
    Enhanced with better error handling and memory management

    Args:
        upload_id: Upload identifier
        filepath: Path to uploaded file
    """
    import traceback
    import gc

    try:
        logger.info(f"Starting background parsing: {filepath}")
        logger.info(f"File size: {uploads[upload_id].get('size_mb', 'unknown')} MB")
        uploads[upload_id]["status"] = "parsing"

        # Parse must-gather
        logger.info("Calling mustgather parser...")
        cluster_state = parse_mustgather(filepath)

        # Store parsed data
        parsed_data[upload_id] = cluster_state
        uploads[upload_id]["status"] = "parsed"
        uploads[upload_id]["ocp_version"] = cluster_state.ocp_version
        uploads[upload_id]["operator_count"] = len(cluster_state.operators)

        logger.info(f"Successfully parsed {len(cluster_state.operators)} operators for upload {upload_id}")

        # Force garbage collection to free memory
        gc.collect()

    except MemoryError as e:
        error_msg = f"Out of memory while parsing must-gather. File may be too large. Try smaller file or increase system memory."
        logger.error(f"MemoryError for upload {upload_id}: {error_msg}")
        logger.error(traceback.format_exc())
        uploads[upload_id]["status"] = "error"
        uploads[upload_id]["error"] = error_msg

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error parsing must-gather for upload {upload_id}: {error_msg}")
        logger.error(traceback.format_exc())
        uploads[upload_id]["status"] = "error"
        uploads[upload_id]["error"] = error_msg

    finally:
        # Always try to free memory
        gc.collect()


def cleanup_upload(upload_id):
    """
    Clean up uploaded files and extracted directories for a specific upload

    Args:
        upload_id: Upload identifier

    Returns:
        dict: Status of cleanup operation
    """
    if upload_id not in uploads:
        return {"success": False, "error": "Upload not found"}

    upload_info = uploads[upload_id]
    filepath = upload_info.get("filepath")
    files_removed = []
    errors = []

    try:
        # Remove the uploaded archive
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
            files_removed.append(filepath)
            logger.info(f"Removed uploaded file: {filepath}")

        # Remove extracted directory (if exists)
        extracted_dir = filepath.replace('.tar.gz', '_extracted').replace('.tar', '_extracted').replace('.zip', '_extracted')
        if os.path.exists(extracted_dir):
            shutil.rmtree(extracted_dir)
            files_removed.append(extracted_dir)
            logger.info(f"Removed extracted directory: {extracted_dir}")

        # Check for /tmp/operatorweb-uploads as well (in case of old config)
        tmp_upload_folder = "/tmp/operatorweb-uploads"
        if os.path.exists(tmp_upload_folder):
            filename = os.path.basename(filepath)
            tmp_filepath = os.path.join(tmp_upload_folder, filename)
            tmp_extracted = tmp_filepath.replace('.tar.gz', '_extracted').replace('.tar', '_extracted').replace('.zip', '_extracted')

            if os.path.exists(tmp_filepath):
                os.remove(tmp_filepath)
                files_removed.append(tmp_filepath)
                logger.info(f"Removed file from /tmp: {tmp_filepath}")

            if os.path.exists(tmp_extracted):
                shutil.rmtree(tmp_extracted)
                files_removed.append(tmp_extracted)
                logger.info(f"Removed extracted directory from /tmp: {tmp_extracted}")

        # Remove from in-memory storage
        del uploads[upload_id]
        if upload_id in parsed_data:
            del parsed_data[upload_id]

        logger.info(f"Successfully cleaned up upload {upload_id}")
        return {
            "success": True,
            "upload_id": upload_id,
            "files_removed": files_removed,
            "message": f"Cleaned up {len(files_removed)} file(s)"
        }

    except Exception as e:
        error_msg = f"Error cleaning up upload {upload_id}: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "upload_id": upload_id,
            "error": error_msg,
            "files_removed": files_removed
        }


def cleanup_all_uploads():
    """
    Clean up all uploads on app shutdown or manual cleanup
    """
    logger.info("Cleaning up all uploads...")
    upload_ids = list(uploads.keys())
    results = []

    for upload_id in upload_ids:
        result = cleanup_upload(upload_id)
        results.append(result)

    # Also clean up /tmp/operatorweb-uploads directory if it exists
    tmp_upload_folder = "/tmp/operatorweb-uploads"
    if os.path.exists(tmp_upload_folder):
        try:
            shutil.rmtree(tmp_upload_folder)
            logger.info(f"Removed /tmp/operatorweb-uploads directory")
        except Exception as e:
            logger.error(f"Error removing /tmp/operatorweb-uploads: {e}")

    return results


# Register cleanup on app shutdown
atexit.register(cleanup_all_uploads)


@app.route('/')
def home():
    """API root endpoint"""
    return jsonify({
        "name": "OperatorWeb API",
        "version": "0.1.0-dev",
        "status": "running",
        "endpoints": {
            "upload": "/api/upload",
            "status": "/api/status/<upload_id>",
            "operators": "/api/operators/<upload_id>",
            "analyze": "/api/analyze/<upload_id>",
            "upgrade_check": "/api/upgrade-check/<upload_id>",
            "cleanup": "DELETE /api/cleanup/<upload_id>",
            "cleanup_all": "DELETE /api/cleanup-all"
        }
    })


@app.route('/api/upload', methods=['POST'])
def upload_mustgather():
    """
    Upload must-gather archive and parse it in background
    Uses streaming to handle large files efficiently

    Returns:
        JSON with upload_id and status
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    # Validate file type
    allowed_extensions = {'.tar.gz', '.tar', '.zip'}
    if not any(file.filename.endswith(ext) for ext in allowed_extensions):
        return jsonify({"error": "Invalid file type. Use .tar.gz, .tar, or .zip"}), 400

    # Generate unique upload ID
    upload_id = str(uuid.uuid4())[:8]
    filepath = os.path.join(UPLOAD_FOLDER, f"{upload_id}_{file.filename}")

    try:
        # Stream file to disk in chunks to avoid memory issues with large files
        logger.info(f"Streaming file upload to {filepath}")
        chunk_size = 8192  # 8KB chunks
        bytes_written = 0

        with open(filepath, 'wb') as f:
            while True:
                chunk = file.stream.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                bytes_written += len(chunk)

        logger.info(f"Successfully saved {bytes_written / (1024*1024):.2f} MB to disk")

        # Store upload metadata
        uploads[upload_id] = {
            "upload_id": upload_id,
            "filename": file.filename,
            "filepath": filepath,
            "uploaded_at": datetime.now().isoformat(),
            "status": "uploaded",
            "size_mb": round(bytes_written / (1024*1024), 2)
        }

        # Start background parsing
        logger.info(f"Starting background parsing for upload {upload_id}")
        thread = threading.Thread(target=parse_in_background, args=(upload_id, filepath))
        thread.daemon = True  # Thread will exit when main program exits
        thread.start()

        # Return immediately
        return jsonify({
            "success": True,
            "upload_id": upload_id,
            "filename": file.filename,
            "size_mb": uploads[upload_id]["size_mb"],
            "message": "File uploaded successfully. Parsing in background.",
            "status": "uploaded"
        })

    except Exception as e:
        logger.error(f"Error during file upload: {e}")
        # Clean up partial file if exists
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({"error": f"Upload failed: {str(e)}"}), 500


@app.route('/api/status/<upload_id>', methods=['GET'])
def get_upload_status(upload_id):
    """
    Get status of uploaded must-gather

    Args:
        upload_id: Upload identifier

    Returns:
        JSON with current status
    """
    if upload_id not in uploads:
        return jsonify({"error": "Upload not found"}), 404

    upload_info = uploads[upload_id]

    return jsonify({
        "upload_id": upload_id,
        "filename": upload_info.get("filename"),
        "status": upload_info.get("status"),
        "uploaded_at": upload_info.get("uploaded_at"),
        "ocp_version": upload_info.get("ocp_version"),
        "operator_count": upload_info.get("operator_count"),
        "error": upload_info.get("error")
    })


@app.route('/api/cleanup/<upload_id>', methods=['DELETE'])
def delete_upload(upload_id):
    """
    Clean up uploaded files and data for a specific upload

    Args:
        upload_id: Upload identifier

    Returns:
        JSON with cleanup status
    """
    result = cleanup_upload(upload_id)

    if result["success"]:
        return jsonify(result), 200
    else:
        return jsonify(result), 404 if "not found" in result.get("error", "").lower() else 500


@app.route('/api/cleanup-all', methods=['DELETE'])
def delete_all_uploads():
    """
    Clean up all uploaded files and data
    Use with caution - removes all uploads!

    Returns:
        JSON with cleanup status
    """
    results = cleanup_all_uploads()

    success_count = sum(1 for r in results if r.get("success"))
    total_count = len(results)

    return jsonify({
        "success": True,
        "message": f"Cleaned up {success_count}/{total_count} uploads",
        "details": results
    })


@app.route('/api/operators/<upload_id>', methods=['GET'])
def get_operators(upload_id):
    """
    Get operators from uploaded must-gather

    Args:
        upload_id: Upload identifier

    Returns:
        JSON with operator list
    """
    # Check if upload exists
    if upload_id not in uploads and upload_id != 'demo':
        return jsonify({"error": "Upload not found"}), 404

    # Return parsed data if available
    if upload_id in parsed_data:
        cluster_state = parsed_data[upload_id]
        return jsonify({
            "upload_id": upload_id,
            "ocp_version": cluster_state.ocp_version,
            "operators": [op.to_dict() for op in cluster_state.operators],
            "count": len(cluster_state.operators),
            "stats": cluster_state.to_dict()["stats"]
        })

    # Fallback: Return mock data for demo
    if upload_id == 'demo':
        operators = [
            {
                "name": "openshift-logging",
                "version": "5.5.0",
                "namespace": "openshift-logging",
                "phase": "Succeeded",
                "csv_name": "cluster-logging.5.5.0"
            },
            {
                "name": "servicemesh-operator",
                "version": "2.3.0",
                "namespace": "openshift-operators",
                "phase": "Succeeded",
                "csv_name": "servicemeshoperator.v2.3.0"
            },
            {
                "name": "elasticsearch-operator",
                "version": "5.5.0",
                "namespace": "openshift-operators-redhat",
                "phase": "Succeeded",
                "csv_name": "elasticsearch-operator.5.5.0"
            }
        ]

        return jsonify({
            "upload_id": upload_id,
            "operators": operators,
            "count": len(operators)
        })

    return jsonify({"error": "No data available for this upload"}), 404


@app.route('/api/problems/<upload_id>', methods=['GET'])
def get_problems(upload_id):
    """
    Get detected problems for uploaded must-gather

    Args:
        upload_id: Upload identifier

    Query Parameters:
        target: Target OCP version for upgrade check (optional)

    Returns:
        JSON with list of problems
    """
    # Check if upload exists
    if upload_id not in uploads and upload_id != 'demo':
        return jsonify({"error": "Upload not found"}), 404

    # Check if parsed data exists
    if upload_id not in parsed_data:
        return jsonify({"error": "No parsed data available"}), 404

    cluster_state = parsed_data[upload_id]
    target_version = request.args.get('target')

    try:
        # Detect problems
        problems = detect_problems(cluster_state, target_version)

        # Group by severity
        critical = [p.to_dict() for p in problems if p.severity == "critical"]
        warnings = [p.to_dict() for p in problems if p.severity == "warning"]
        info = [p.to_dict() for p in problems if p.severity == "info"]

        return jsonify({
            "upload_id": upload_id,
            "ocp_version": cluster_state.ocp_version,
            "target_version": target_version or cluster_state.ocp_version,
            "problems": {
                "critical": critical,
                "warnings": warnings,
                "info": info
            },
            "stats": {
                "total": len(problems),
                "critical": len(critical),
                "warnings": len(warnings),
                "info": len(info)
            }
        })

    except Exception as e:
        logger.error(f"Error detecting problems: {e}")
        return jsonify({"error": f"Error detecting problems: {str(e)}"}), 500


@app.route('/api/recommendations/<upload_id>', methods=['GET'])
def get_recommendations(upload_id):
    """
    Get recommendations for uploaded must-gather

    Args:
        upload_id: Upload identifier

    Query Parameters:
        target: Target OCP version (optional)

    Returns:
        JSON with list of recommendations
    """
    # Check if upload exists
    if upload_id not in uploads and upload_id != 'demo':
        return jsonify({"error": "Upload not found"}), 404

    # Check if parsed data exists
    if upload_id not in parsed_data:
        return jsonify({"error": "No parsed data available"}), 404

    cluster_state = parsed_data[upload_id]
    target_version = request.args.get('target')

    try:
        # Detect problems first
        problems = detect_problems(cluster_state, target_version)

        # Generate recommendations
        recommendations = generate_recommendations(problems, cluster_state)

        # Group by priority
        critical = [r.to_dict() for r in recommendations if r.priority == "critical"]
        high = [r.to_dict() for r in recommendations if r.priority == "high"]
        medium = [r.to_dict() for r in recommendations if r.priority == "medium"]
        low = [r.to_dict() for r in recommendations if r.priority == "low"]

        return jsonify({
            "upload_id": upload_id,
            "ocp_version": cluster_state.ocp_version,
            "target_version": target_version or cluster_state.ocp_version,
            "recommendations": {
                "critical": critical,
                "high": high,
                "medium": medium,
                "low": low
            },
            "stats": {
                "total": len(recommendations),
                "critical": len(critical),
                "high": len(high),
                "medium": len(medium),
                "low": len(low)
            }
        })

    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        return jsonify({"error": f"Error generating recommendations: {str(e)}"}), 500


@app.route('/api/dependencies/<upload_id>', methods=['GET'])
def get_dependencies(upload_id):
    """
    Get dependency graph for uploaded must-gather

    Args:
        upload_id: Upload identifier

    Returns:
        JSON with dependency graph (nodes and edges)
    """
    # Check if upload exists
    if upload_id not in uploads and upload_id != 'demo':
        return jsonify({"error": "Upload not found"}), 404

    # Check if parsed data exists
    if upload_id not in parsed_data:
        return jsonify({"error": "No parsed data available"}), 404

    cluster_state = parsed_data[upload_id]

    try:
        # Build dependency graph
        analyzer = DependencyAnalyzer(cluster_state)
        analyzer.build_graph()

        # Get circular dependencies
        cycles = analyzer.detect_circular_dependencies()

        # Get missing dependencies
        missing = analyzer.find_missing_dependencies()

        # Convert to JSON format
        graph_data = analyzer.to_json()

        # Add additional analysis
        graph_data["circular_dependencies"] = [
            {"cycle": cycle} for cycle in cycles
        ]
        graph_data["missing_dependencies"] = missing

        return jsonify(graph_data)

    except Exception as e:
        logger.error(f"Error building dependency graph: {e}")
        return jsonify({"error": f"Error building dependency graph: {str(e)}"}), 500


@app.route('/api/analyze/<upload_id>', methods=['GET'])
def analyze_cluster(upload_id):
    """
    Run full analysis on uploaded must-gather

    Args:
        upload_id: Upload identifier

    Returns:
        JSON with analysis results
    """
    if upload_id not in uploads and upload_id != 'demo':
        return jsonify({"error": "Upload not found"}), 404

    # TODO: Implement full analysis

    return jsonify({
        "upload_id": upload_id,
        "status": "not_implemented",
        "message": "Analysis will be implemented in Week 2"
    })


def get_upgrade_path_requirements(operator_name, current_ver, target_ver, upgrade_requirements):
    """
    Get upgrade requirements for a specific operator upgrade path

    Args:
        operator_name: Name of the operator
        current_ver: Current version string
        target_ver: Target version string
        upgrade_requirements: Upgrade requirements data

    Returns:
        dict: Upgrade requirements or None
    """
    if operator_name not in upgrade_requirements.get("operators", {}):
        return None

    # Create upgrade path key
    path_key = f"{current_ver}->{target_ver}"

    operator_reqs = upgrade_requirements["operators"][operator_name]

    # Try exact match first
    if path_key in operator_reqs:
        return operator_reqs[path_key]

    # Try to find a matching path (e.g., 5.4.0->5.5.0 might match 5.4.x->5.5.x)
    for req_path, req_data in operator_reqs.items():
        # Simple version matching (could be improved)
        if req_path == path_key or req_path.startswith(f"{current_ver}->"):
            return req_data

    return None


@app.route('/api/upgrade-check/<upload_id>', methods=['GET'])
def upgrade_check(upload_id):
    """
    Check upgrade compatibility with pre-upgrade requirements

    Args:
        upload_id: Upload identifier

    Query Parameters:
        target: Target OCP version (e.g., "4.18" or "4.18.0")

    Returns:
        JSON with upgrade compatibility results including pre-upgrade actions
    """
    target_version = request.args.get('target')
    if not target_version:
        return jsonify({"error": "Target version required"}), 400

    if upload_id not in parsed_data:
        return jsonify({"error": "Upload not found or not yet parsed"}), 404

    cluster_state = parsed_data[upload_id]

    try:
        # Load compatibility matrix
        compat_matrix_path = os.path.join(
            os.path.dirname(__file__), '../../data/reference-data/compatibility_matrix.json'
        )
        upgrade_req_path = os.path.join(
            os.path.dirname(__file__), '../../data/reference-data/upgrade_requirements.json'
        )
        operator_catalog_path = os.path.join(
            os.path.dirname(__file__), '../../data/reference-data/operator_catalog.json'
        )
        operator_commands_path = os.path.join(
            os.path.dirname(__file__), '../../data/reference-data/operator_commands.json'
        )

        with open(compat_matrix_path, 'r') as f:
            compat_data = json.load(f)

        # Load upgrade requirements (optional - will continue without if missing)
        upgrade_requirements = {}
        try:
            with open(upgrade_req_path, 'r') as f:
                upgrade_requirements = json.load(f)
        except FileNotFoundError:
            logger.warning("Upgrade requirements file not found, continuing without it")
            upgrade_requirements = {"operators": {}, "general_requirements": {}}

        # Load operator catalog (optional - will continue without if missing)
        operator_catalog = {}
        try:
            with open(operator_catalog_path, 'r') as f:
                operator_catalog_data = json.load(f)
                operator_catalog = operator_catalog_data.get("operators", {})
        except FileNotFoundError:
            logger.warning("Operator catalog file not found, continuing without it")
            operator_catalog = {}

        # Load operator commands (optional - will continue without if missing)
        operator_commands = {}
        try:
            with open(operator_commands_path, 'r') as f:
                operator_commands_data = json.load(f)
                operator_commands = operator_commands_data.get("operators", {})
        except FileNotFoundError:
            logger.warning("Operator commands file not found, continuing without it")
            operator_commands = {}

        # Normalize target version (remove patch if present: "4.18.0" -> "4.18")
        target_ver_normalized = '.'.join(target_version.split('.')[:2])

        if target_ver_normalized not in compat_data["ocp_versions"]:
            return jsonify({
                "error": f"Unknown target version: {target_version}. Available versions: {', '.join(compat_data['ocp_versions'].keys())}"
            }), 400

        target_operators = compat_data["ocp_versions"][target_ver_normalized]["operators"]

        # Results categorized by compatibility status
        results = {
            "compatible": [],
            "needs_upgrade": [],
            "incompatible": [],
            "unknown": []
        }

        for op in cluster_state.operators:
            # Get operator catalog info
            catalog_info = operator_catalog.get(op.name, {})
            operator_source = catalog_info.get("source", "unknown")
            operator_support = catalog_info.get("support", "Unknown")
            operator_vendor = catalog_info.get("vendor", None)
            operator_deprecated = catalog_info.get("deprecated", False)
            operator_note = catalog_info.get("note", None)

            if op.name not in target_operators:
                unknown_op = {
                    "name": op.name,
                    "current_version": op.version,
                    "namespace": op.namespace,
                    "reason": "Not in compatibility matrix",
                    "source": operator_source,
                    "support": operator_support
                }
                if operator_vendor:
                    unknown_op["vendor"] = operator_vendor
                if operator_note:
                    unknown_op["note"] = operator_note
                # Add operator commands and enhanced info
                if op.name in operator_commands:
                    cmd_data = operator_commands[op.name]
                    unknown_op["installation_commands"] = cmd_data.get("installation", {})
                    unknown_op["upgrade_commands"] = cmd_data.get("upgrade", {})
                    unknown_op["enhanced_info"] = cmd_data.get("enhanced_info", {})
                results["unknown"].append(unknown_op)
                continue

            compat = target_operators[op.name]

            try:
                # Parse versions - normalize version strings first
                def normalize_version(ver_str):
                    """Normalize version string for parsing (handle snapshot, rc, etc.)"""
                    if not ver_str:
                        return None
                    # Remove common suffixes that cause parsing issues
                    ver_str = str(ver_str)
                    ver_str = ver_str.replace('-snapshot', '')
                    ver_str = ver_str.replace('-rc', '')
                    ver_str = ver_str.replace('-beta', '')
                    ver_str = ver_str.replace('-alpha', '')
                    return ver_str.strip()

                current_ver = normalize_version(op.version)
                min_ver_str = normalize_version(compat["min_version"]) if compat["min_version"] else None
                rec_ver_str = normalize_version(compat["recommended"]) if compat["recommended"] else None

                current = version.parse(current_ver) if current_ver else None
                min_ver = version.parse(min_ver_str) if min_ver_str else None
                recommended = version.parse(rec_ver_str) if rec_ver_str else None

                # Get upgrade requirements for this operator
                upgrade_reqs = get_upgrade_path_requirements(
                    op.name,
                    op.version,
                    compat["recommended"] if compat["recommended"] else compat["min_version"],
                    upgrade_requirements
                )

                # Categorize compatibility
                if min_ver and current < min_ver:
                    # Incompatible: current version is below minimum required
                    incompatible_op = {
                        "name": op.name,
                        "current_version": op.version,
                        "target_version": compat["recommended"],
                        "min_required": compat["min_version"],
                        "namespace": op.namespace,
                        "recommended": compat["recommended"],
                        "reason": f"Version {op.version} is below minimum required {compat['min_version']}",
                        "upgrade_required": True,
                        "source": operator_source,
                        "support": operator_support,
                        "deprecated": operator_deprecated
                    }
                    if operator_vendor:
                        incompatible_op["vendor"] = operator_vendor
                    if operator_note:
                        incompatible_op["note"] = operator_note
                    if upgrade_reqs:
                        incompatible_op["pre_upgrade_actions"] = upgrade_reqs.get("pre_upgrade_actions", [])
                        incompatible_op["breaking_changes"] = upgrade_reqs.get("breaking_changes", [])
                        incompatible_op["known_issues"] = upgrade_reqs.get("known_issues", [])
                        incompatible_op["estimated_downtime"] = upgrade_reqs.get("estimated_downtime", "Unknown")
                        incompatible_op["rollback_supported"] = upgrade_reqs.get("rollback_supported", False)
                    # Add operator commands and enhanced info
                    if op.name in operator_commands:
                        cmd_data = operator_commands[op.name]
                        incompatible_op["installation_commands"] = cmd_data.get("installation", {})
                        incompatible_op["upgrade_commands"] = cmd_data.get("upgrade", {})
                        incompatible_op["enhanced_info"] = cmd_data.get("enhanced_info", {})
                    results["incompatible"].append(incompatible_op)

                elif recommended and current < recommended:
                    # Needs upgrade: meets minimum but below recommended
                    needs_upgrade_op = {
                        "name": op.name,
                        "current_version": op.version,
                        "target_version": compat["recommended"],
                        "namespace": op.namespace,
                        "recommended": compat["recommended"],
                        "reason": f"Upgrade to {compat['recommended']} recommended",
                        "upgrade_required": False,
                        "upgrade_recommended": True,
                        "source": operator_source,
                        "support": operator_support,
                        "deprecated": operator_deprecated
                    }
                    if operator_vendor:
                        needs_upgrade_op["vendor"] = operator_vendor
                    if operator_note:
                        needs_upgrade_op["note"] = operator_note
                    if upgrade_reqs:
                        needs_upgrade_op["pre_upgrade_actions"] = upgrade_reqs.get("pre_upgrade_actions", [])
                        needs_upgrade_op["breaking_changes"] = upgrade_reqs.get("breaking_changes", [])
                        needs_upgrade_op["known_issues"] = upgrade_reqs.get("known_issues", [])
                        needs_upgrade_op["estimated_downtime"] = upgrade_reqs.get("estimated_downtime", "Unknown")
                        needs_upgrade_op["rollback_supported"] = upgrade_reqs.get("rollback_supported", True)
                    # Add operator commands and enhanced info
                    if op.name in operator_commands:
                        cmd_data = operator_commands[op.name]
                        needs_upgrade_op["installation_commands"] = cmd_data.get("installation", {})
                        needs_upgrade_op["upgrade_commands"] = cmd_data.get("upgrade", {})
                        needs_upgrade_op["enhanced_info"] = cmd_data.get("enhanced_info", {})
                    results["needs_upgrade"].append(needs_upgrade_op)

                else:
                    # Compatible: at or above recommended version
                    if recommended and current > recommended:
                        # Above recommended - may need to check if this is too new
                        status = f"Version {op.version} is newer than recommended {compat['recommended']}"
                        upgrade_note = "Currently running newer version - verify compatibility"
                    else:
                        # At recommended version
                        status = "At recommended version - ready for upgrade"
                        upgrade_note = None

                    compatible_op = {
                        "name": op.name,
                        "current_version": op.version,
                        "target_version": compat["recommended"] or "N/A",
                        "namespace": op.namespace,
                        "status": status,
                        "upgrade_required": False,
                        "source": operator_source,
                        "support": operator_support,
                        "deprecated": operator_deprecated
                    }
                    if operator_vendor:
                        compatible_op["vendor"] = operator_vendor
                    if upgrade_note:
                        compatible_op["note"] = upgrade_note
                    if operator_note:
                        compatible_op["catalog_note"] = operator_note
                    # Add operator commands and enhanced info
                    if op.name in operator_commands:
                        cmd_data = operator_commands[op.name]
                        compatible_op["installation_commands"] = cmd_data.get("installation", {})
                        compatible_op["upgrade_commands"] = cmd_data.get("upgrade", {})
                        compatible_op["enhanced_info"] = cmd_data.get("enhanced_info", {})
                    results["compatible"].append(compatible_op)

            except Exception as e:
                logger.warning(f"Error parsing version for {op.name}: {e}")
                unknown_op_error = {
                    "name": op.name,
                    "current_version": op.version,
                    "namespace": op.namespace,
                    "reason": f"Version parsing error: {str(e)}",
                    "source": operator_source,
                    "support": operator_support
                }
                if operator_vendor:
                    unknown_op_error["vendor"] = operator_vendor
                if operator_note:
                    unknown_op_error["note"] = operator_note
                results["unknown"].append(unknown_op_error)

        # Calculate readiness score
        total = len(cluster_state.operators)
        compatible_count = len(results["compatible"]) + len(results["needs_upgrade"])
        readiness_score = (compatible_count / total * 100) if total > 0 else 0

        # Determine overall status
        if len(results["incompatible"]) > 0:
            overall_status = "blocked"
        elif len(results["needs_upgrade"]) > 0:
            overall_status = "needs_attention"
        else:
            overall_status = "ready"

        return jsonify({
            "upload_id": upload_id,
            "current_version": cluster_state.ocp_version,
            "target_version": target_ver_normalized,
            "readiness_score": round(readiness_score, 1),
            "overall_status": overall_status,
            "operators": results,
            "stats": {
                "total": total,
                "compatible": len(results["compatible"]),
                "needs_upgrade": len(results["needs_upgrade"]),
                "incompatible": len(results["incompatible"]),
                "unknown": len(results["unknown"])
            },
            "summary": {
                "ready": len(results["compatible"]),
                "upgrade_recommended": len(results["needs_upgrade"]),
                "blockers": len(results["incompatible"]),
                "unknown": len(results["unknown"])
            },
            "general_requirements": upgrade_requirements.get("general_requirements", {}),
            "upgrade_path_summary": {
                "total_operators": total,
                "operators_requiring_action": len(results["incompatible"]) + len(results["needs_upgrade"]),
                "critical_blockers": len(results["incompatible"]),
                "has_breaking_changes": any(
                    op.get("breaking_changes") for op in results["incompatible"] + results["needs_upgrade"]
                ),
                "estimated_total_downtime": "Varies by operator - see individual operator details"
            }
        })

    except FileNotFoundError:
        logger.error(f"Compatibility matrix not found at {compat_matrix_path}")
        return jsonify({"error": "Compatibility data not available"}), 500
    except Exception as e:
        logger.error(f"Error checking upgrade compatibility: {e}")
        return jsonify({"error": f"Error checking upgrade compatibility: {str(e)}"}), 500


@app.route('/api/operator-commands/<operator_name>', methods=['GET'])
def get_operator_commands_by_name(operator_name):
    """
    Get installation and upgrade commands for a specific operator

    Args:
        operator_name: Name of the operator

    Returns:
        JSON with installation commands, upgrade commands, and enhanced information
    """
    try:
        operator_commands_path = os.path.join(
            os.path.dirname(__file__), '../../data/reference-data/operator_commands.json'
        )

        with open(operator_commands_path, 'r') as f:
            commands_data = json.load(f)

        operators = commands_data.get("operators", {})

        if operator_name not in operators:
            return jsonify({"error": f"Operator '{operator_name}' not found in commands database"}), 404

        operator_data = operators[operator_name]

        return jsonify({
            "operator_name": operator_name,
            "installation": operator_data.get("installation", {}),
            "upgrade": operator_data.get("upgrade", {}),
            "enhanced_info": operator_data.get("enhanced_info", {}),
            "disconnected_installation": operator_data.get("disconnected_installation", {}),
            "disconnected_upgrade": operator_data.get("disconnected_upgrade", {})
        })

    except FileNotFoundError:
        logger.error("Operator commands file not found")
        return jsonify({"error": "Operator commands data not available"}), 500
    except Exception as e:
        logger.error(f"Error getting operator commands: {e}")
        return jsonify({"error": f"Error getting operator commands: {str(e)}"}), 500


# =============================================================================
# DATA MANAGEMENT ENDPOINTS - Manual Entry
# =============================================================================

def save_json_file(filepath, data):
    """Helper to save JSON data with formatting"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


@app.route('/api/admin/operator-catalog', methods=['GET'])
def get_operator_catalog():
    """Get full operator catalog for editing"""
    try:
        catalog_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/operator_catalog.json')
        with open(catalog_path, 'r') as f:
            catalog = json.load(f)
        return jsonify(catalog)
    except Exception as e:
        logger.error(f"Error loading operator catalog: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/operator-catalog', methods=['POST'])
def add_operator_to_catalog():
    """Add or update an operator in the catalog"""
    try:
        data = request.json
        operator_name = data.get('name')

        if not operator_name:
            return jsonify({"error": "Operator name is required"}), 400

        catalog_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/operator_catalog.json')

        # Load existing catalog
        with open(catalog_path, 'r') as f:
            catalog = json.load(f)

        # Add or update operator
        catalog['operators'][operator_name] = {
            "source": data.get('source', 'community'),
            "support": data.get('support', 'Community supported'),
            "vendor": data.get('vendor'),
            "description": data.get('description', ''),
            "documentation": data.get('documentation', ''),
            "category": data.get('category', 'Other'),
            "deprecated": data.get('deprecated', False),
            "deprecation_note": data.get('deprecation_note'),
            "note": data.get('note')
        }

        # Save catalog
        save_json_file(catalog_path, catalog)

        logger.info(f"Added/updated operator in catalog: {operator_name}")
        return jsonify({"success": True, "message": f"Operator '{operator_name}' saved successfully"}), 200

    except Exception as e:
        logger.error(f"Error saving operator to catalog: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/operator-catalog/<operator_name>', methods=['DELETE'])
def delete_operator_from_catalog(operator_name):
    """Delete an operator from the catalog"""
    try:
        catalog_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/operator_catalog.json')

        # Load existing catalog
        with open(catalog_path, 'r') as f:
            catalog = json.load(f)

        # Delete operator if exists
        if operator_name in catalog['operators']:
            del catalog['operators'][operator_name]
            save_json_file(catalog_path, catalog)
            logger.info(f"Deleted operator from catalog: {operator_name}")
            return jsonify({"success": True, "message": f"Operator '{operator_name}' deleted successfully"}), 200
        else:
            return jsonify({"error": f"Operator '{operator_name}' not found"}), 404

    except Exception as e:
        logger.error(f"Error deleting operator from catalog: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/compatibility-matrix', methods=['GET'])
def get_compatibility_matrix():
    """Get full compatibility matrix for editing"""
    try:
        matrix_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/compatibility_matrix.json')
        with open(matrix_path, 'r') as f:
            matrix = json.load(f)
        return jsonify(matrix)
    except Exception as e:
        logger.error(f"Error loading compatibility matrix: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/compatibility-matrix', methods=['POST'])
def add_compatibility_entry():
    """Add or update a compatibility entry"""
    try:
        data = request.json
        ocp_version = data.get('ocp_version')
        operator_name = data.get('operator_name')

        if not ocp_version or not operator_name:
            return jsonify({"error": "OCP version and operator name are required"}), 400

        matrix_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/compatibility_matrix.json')

        # Load existing matrix
        with open(matrix_path, 'r') as f:
            matrix = json.load(f)

        # Ensure OCP version exists
        if ocp_version not in matrix['ocp_versions']:
            matrix['ocp_versions'][ocp_version] = {"operators": {}}

        # Add or update compatibility entry
        matrix['ocp_versions'][ocp_version]['operators'][operator_name] = {
            "min_version": data.get('min_version'),
            "max_version": data.get('max_version'),
            "recommended": data.get('recommended')
        }

        # Save matrix
        save_json_file(matrix_path, matrix)

        logger.info(f"Added/updated compatibility entry: {operator_name} for OCP {ocp_version}")
        return jsonify({"success": True, "message": f"Compatibility entry saved for OCP {ocp_version}"}), 200

    except Exception as e:
        logger.error(f"Error saving compatibility entry: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/compatibility-matrix/<ocp_version>/<operator_name>', methods=['DELETE'])
def delete_compatibility_entry(ocp_version, operator_name):
    """Delete a compatibility entry"""
    try:
        matrix_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/compatibility_matrix.json')

        # Load existing matrix
        with open(matrix_path, 'r') as f:
            matrix = json.load(f)

        # Delete entry if exists
        if ocp_version in matrix['ocp_versions']:
            if operator_name in matrix['ocp_versions'][ocp_version]['operators']:
                del matrix['ocp_versions'][ocp_version]['operators'][operator_name]
                save_json_file(matrix_path, matrix)
                logger.info(f"Deleted compatibility entry: {operator_name} for OCP {ocp_version}")
                return jsonify({"success": True, "message": "Compatibility entry deleted"}), 200

        return jsonify({"error": "Compatibility entry not found"}), 404

    except Exception as e:
        logger.error(f"Error deleting compatibility entry: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/upgrade-requirements', methods=['GET'])
def get_upgrade_requirements():
    """Get upgrade requirements for editing"""
    try:
        req_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/upgrade_requirements.json')
        with open(req_path, 'r') as f:
            requirements = json.load(f)
        return jsonify(requirements)
    except Exception as e:
        logger.error(f"Error loading upgrade requirements: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/upgrade-requirements', methods=['POST'])
def add_upgrade_requirement():
    """Add or update upgrade requirements for an operator"""
    try:
        data = request.json
        operator_name = data.get('operator_name')
        version_path = data.get('version_path')  # e.g., "v1.0->v2.0"

        if not operator_name or not version_path:
            return jsonify({"error": "Operator name and version path are required"}), 400

        req_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/upgrade_requirements.json')

        # Load existing requirements
        with open(req_path, 'r') as f:
            requirements = json.load(f)

        # Ensure operator exists in requirements
        if operator_name not in requirements['operators']:
            requirements['operators'][operator_name] = {}

        # Add or update version path requirements
        requirements['operators'][operator_name][version_path] = {
            "pre_upgrade_actions": data.get('pre_upgrade_actions', []),
            "breaking_changes": data.get('breaking_changes', []),
            "known_issues": data.get('known_issues', []),
            "estimated_downtime": data.get('estimated_downtime', '5-10 minutes'),
            "rollback_supported": data.get('rollback_supported', True)
        }

        # Save requirements
        save_json_file(req_path, requirements)

        logger.info(f"Added/updated upgrade requirements: {operator_name} {version_path}")
        return jsonify({"success": True, "message": "Upgrade requirements saved"}), 200

    except Exception as e:
        logger.error(f"Error saving upgrade requirements: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/ocp-versions', methods=['GET'])
def get_ocp_versions():
    """Get list of available OCP versions"""
    try:
        matrix_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/compatibility_matrix.json')
        with open(matrix_path, 'r') as f:
            matrix = json.load(f)
        versions = sorted(matrix['ocp_versions'].keys())
        return jsonify({"versions": versions})
    except Exception as e:
        logger.error(f"Error loading OCP versions: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/categories', methods=['GET'])
def get_categories():
    """Get list of operator categories"""
    categories = [
        "Observability",
        "CI/CD",
        "Storage",
        "Security",
        "Developer Tools",
        "Databases",
        "Virtualization",
        "Serverless",
        "Networking",
        "Hardware",
        "Backup",
        "Messaging",
        "Registry",
        "Management",
        "AI/ML",
        "Other"
    ]
    return jsonify({"categories": categories})


@app.route('/api/admin/operator-commands', methods=['GET'])
def get_all_operator_commands():
    """Get all operator commands"""
    try:
        commands_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/operator_commands.json')
        with open(commands_path, 'r') as f:
            commands = json.load(f)
        return jsonify(commands)
    except Exception as e:
        logger.error(f"Error loading operator commands: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/operator-commands/<operator_name>', methods=['POST'])
def add_operator_commands(operator_name):
    """Add or update operator commands"""
    try:
        commands_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/operator_commands.json')

        # Load existing commands
        try:
            with open(commands_path, 'r') as f:
                commands = json.load(f)
        except FileNotFoundError:
            commands = {"operators": {}}

        data = request.get_json()

        # Validate required fields
        if not data:
            return jsonify({"error": "No data provided"}), 400

        # Update or add operator commands
        if "operators" not in commands:
            commands["operators"] = {}

        commands["operators"][operator_name] = {
            "installation": data.get("installation", {}),
            "upgrade": data.get("upgrade", {}),
            "enhanced_info": data.get("enhanced_info", {})
        }

        # Save commands
        save_json_file(commands_path, commands)

        logger.info(f"Added/updated operator commands: {operator_name}")
        return jsonify({"success": True, "message": "Operator commands saved"}), 200

    except Exception as e:
        logger.error(f"Error saving operator commands: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/operator-commands/<operator_name>', methods=['DELETE'])
def delete_operator_commands(operator_name):
    """Delete operator commands"""
    try:
        commands_path = os.path.join(os.path.dirname(__file__), '../../data/reference-data/operator_commands.json')

        with open(commands_path, 'r') as f:
            commands = json.load(f)

        if operator_name in commands.get("operators", {}):
            del commands["operators"][operator_name]
            save_json_file(commands_path, commands)
            logger.info(f"Deleted operator commands: {operator_name}")
            return jsonify({"success": True, "message": "Operator commands deleted"}), 200
        else:
            return jsonify({"error": "Operator not found"}), 404

    except Exception as e:
        logger.error(f"Error deleting operator commands: {e}")
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    print("=" * 50)
    print("OperatorWeb API Server")
    print("=" * 50)
    print("Frontend: http://localhost:5173")
    print("Backend:  http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000, host='0.0.0.0')
