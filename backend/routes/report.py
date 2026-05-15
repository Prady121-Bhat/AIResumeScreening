"""
PDF report download route.
"""
import json
from flask import Blueprint, request, jsonify, send_file
import io
from services.report_generator import generate_ats_report

report_bp = Blueprint("report", __name__, url_prefix="/api")


@report_bp.route("/report", methods=["POST"])
def download_report():
    """
    Generate and return a PDF ATS report.
    Accepts the same JSON payload as the /analyze response.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        pdf_bytes = generate_ats_report(data)
    except Exception as e:
        return jsonify({"error": f"Failed to generate report: {str(e)}"}), 500

    candidate_name = data.get("name", "candidate").replace(" ", "_")
    filename = f"ATS_Report_{candidate_name}.pdf"

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )
