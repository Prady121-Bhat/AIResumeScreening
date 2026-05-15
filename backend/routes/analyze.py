"""
Resume analysis route — the core ATS endpoint.

POST /api/analyze
  Form fields:
    resume       (file, required)  — PDF resume
    job_description (text, optional) — used ONLY for role prediction context

Returns full ATS analysis JSON.
"""
import os
import json
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request

from services.parser import extract_resume_text
from services.resume_parser import parse_resume
from services.predictor import predict_role
from services.matcher import calculate_ats, generate_ats_insights
from utils.helpers import validate_upload, safe_filename, sanitize_text, ensure_upload_dir
from models.database import db
from models.resume_record import ResumeRecord

analyze_bp = Blueprint("analyze", __name__, url_prefix="/api")


@analyze_bp.route("/analyze", methods=["POST"])
def analyze_resume():
    # ── File validation ──────────────────────────────────────────────────────
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    file = request.files["resume"]
    is_valid, error_msg = validate_upload(file)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    # ── Save file securely ───────────────────────────────────────────────────
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    ensure_upload_dir(upload_folder)
    filename = safe_filename(file.filename)
    file_path = os.path.join(upload_folder, filename)
    file.seek(0)
    file.save(file_path)

    # ── Extract text ─────────────────────────────────────────────────────────
    file.seek(0)
    try:
        raw_text = extract_resume_text(file)
    except Exception as e:
        return jsonify({"error": f"Failed to parse PDF: {str(e)}"}), 422

    if not raw_text.strip():
        return jsonify({"error": "Could not extract text from PDF. Ensure it is not scanned/image-only."}), 422

    raw_text = sanitize_text(raw_text)

    # ── Job description (optional — used only for prediction context) ────────
    job_description = request.form.get("job_description", "").strip()

    # ── Parse resume details ─────────────────────────────────────────────────
    parsed = parse_resume(raw_text)

    # ── Role prediction ──────────────────────────────────────────────────────
    # Combine resume + JD for prediction only (improves context)
    prediction_text = raw_text.lower()
    if job_description:
        prediction_text = prediction_text + " " + job_description.lower()

    try:
        predicted_role, confidence, role_probabilities = predict_role(prediction_text)
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 503

    # ── ATS scoring — resume text ONLY, no JD ───────────────────────────────
    ats_score, matched_skills, missing_skills = calculate_ats(
        predicted_role,
        raw_text,  # original case — matcher lowercases internally
    )

    # ── Insights ─────────────────────────────────────────────────────────────
    insights = generate_ats_insights(ats_score, matched_skills, missing_skills, predicted_role)

    # ── Build response ───────────────────────────────────────────────────────
    result = {
        # Candidate info
        "name": parsed["name"],
        "email": parsed["email"],
        "phone": parsed["phone"],
        "linkedin": parsed["linkedin"],
        "github": parsed["github"],
        "skills": parsed["skills"],
        "education": parsed["education"],
        "certifications": parsed["certifications"],
        "experience": parsed["experience"],
        "projects": parsed["projects"],
        "resume_summary": parsed["summary"],

        # Prediction
        "predicted_role": predicted_role,
        "confidence": confidence,
        "role_probabilities": role_probabilities,

        # ATS
        "ats_score": ats_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,

        # Insights
        "strengths": insights["strengths"],
        "weaknesses": insights["weaknesses"],
        "suggestions": insights["suggestions"],
        "keyword_density": insights["keyword_density"],
    }

    # ── Persist to DB (optional — works even without auth) ───────────────────
    try:
        user_id = None
        try:
            verify_jwt_in_request(optional=True)
            uid = get_jwt_identity()
            user_id = int(uid) if uid else None
        except Exception:
            pass

        record = ResumeRecord(
            user_id=user_id,
            filename=filename,
            candidate_name=parsed["name"],
            candidate_email=parsed["email"],
            candidate_phone=parsed["phone"],
            predicted_role=predicted_role,
            confidence=confidence,
            ats_score=ats_score,
            resume_summary=parsed["summary"],
        )
        record.set_json("matched_skills", matched_skills)
        record.set_json("missing_skills", missing_skills)
        record.set_json("strengths", insights["strengths"])
        record.set_json("weaknesses", insights["weaknesses"])
        record.set_json("suggestions", insights["suggestions"])
        db.session.add(record)
        db.session.commit()
        result["record_id"] = record.id
    except Exception:
        pass  # DB errors should not break the analysis response

    return jsonify(result)
