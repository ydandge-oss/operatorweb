#!/usr/bin/env python3
"""
OperatorWeb Flask API

REST API backend for OperatorWeb frontend.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
UPLOAD_FOLDER = '/tmp/operatorweb-uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# In-memory storage (replace with database later)
uploads = {}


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
    Upload must-gather archive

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
        "status": "uploaded"
    }

    # TODO: Parse must-gather in background

    return jsonify({
        "success": True,
        "upload_id": upload_id,
        "filename": file.filename,
        "message": "File uploaded successfully"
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

    # TODO: Parse must-gather and extract real operators
    # For now, return mock data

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
        },
        {
            "name": "jaeger-operator",
            "version": "1.42.0",
            "namespace": "openshift-distributed-tracing",
            "phase": "Succeeded",
            "csv_name": "jaeger-operator.v1.42.0"
        },
        {
            "name": "kiali-operator",
            "version": "1.65.0",
            "namespace": "openshift-operators",
            "phase": "Succeeded",
            "csv_name": "kiali-operator.v1.65.0"
        }
    ]

    return jsonify({
        "upload_id": upload_id,
        "operators": operators,
        "count": len(operators)
    })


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
