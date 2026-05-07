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
UPLOAD_FOLDER = '/tmp/operatorweb-uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# In-memory storage (replace with database later)
uploads = {}
parsed_data = {}  # Store parsed cluster states


@app.route('/')
def home():
    """API root endpoint"""
    return jsonify({
        "name": "OperatorWeb API",
        "version": "0.1.0-dev",
        "status": "running",
        "endpoints": {
            "upload": "/api/upload",
            "operators": "/api/operators/<upload_id>",
            "analyze": "/api/analyze/<upload_id>",
            "upgrade_check": "/api/upgrade-check/<upload_id>"
        }
    })


@app.route('/api/upload', methods=['POST'])
def upload_mustgather():
    """
    Upload must-gather archive and parse it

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

    # Save file
    filepath = os.path.join(UPLOAD_FOLDER, f"{upload_id}_{file.filename}")
    file.save(filepath)

    # Store upload metadata
    uploads[upload_id] = {
        "upload_id": upload_id,
        "filename": file.filename,
        "filepath": filepath,
        "uploaded_at": datetime.now().isoformat(),
        "status": "parsing"
    }

    # Parse must-gather
    try:
        logger.info(f"Parsing must-gather: {filepath}")
        cluster_state = parse_mustgather(filepath)

        # Store parsed data
        parsed_data[upload_id] = cluster_state
        uploads[upload_id]["status"] = "parsed"
        uploads[upload_id]["ocp_version"] = cluster_state.ocp_version
        uploads[upload_id]["operator_count"] = len(cluster_state.operators)

        logger.info(f"Successfully parsed {len(cluster_state.operators)} operators")

        return jsonify({
            "success": True,
            "upload_id": upload_id,
            "filename": file.filename,
            "message": "File uploaded and parsed successfully",
            "ocp_version": cluster_state.ocp_version,
            "operator_count": len(cluster_state.operators)
        })

    except Exception as e:
        logger.error(f"Error parsing must-gather: {e}")
        uploads[upload_id]["status"] = "parse_error"
        uploads[upload_id]["error"] = str(e)

        return jsonify({
            "success": False,
            "upload_id": upload_id,
            "error": f"Error parsing must-gather: {str(e)}"
        }), 500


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


@app.route('/api/upgrade-check/<upload_id>', methods=['GET'])
def upgrade_check(upload_id):
    """
    Check upgrade compatibility

    Args:
        upload_id: Upload identifier

    Query Parameters:
        target: Target OCP version (e.g., "4.18.0")

    Returns:
        JSON with upgrade compatibility results
    """
    target_version = request.args.get('target')
    if not target_version:
        return jsonify({"error": "Target version required"}), 400

    if upload_id not in uploads and upload_id != 'demo':
        return jsonify({"error": "Upload not found"}), 404

    # TODO: Implement upgrade compatibility check

    return jsonify({
        "upload_id": upload_id,
        "target_version": target_version,
        "status": "not_implemented",
        "message": "Upgrade check will be implemented in Week 3"
    })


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
