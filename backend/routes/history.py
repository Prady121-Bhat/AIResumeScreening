"""
Resume history routes — list, search, delete past analyses.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.database import db
from models.resume_record import ResumeRecord

history_bp = Blueprint("history", __name__, url_prefix="/api/history")


@history_bp.route("/", methods=["GET"])
@jwt_required()
def get_history():
    user_id = int(get_jwt_identity())
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    search = request.args.get("search", "").strip()

    query = ResumeRecord.query.filter_by(user_id=user_id)

    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(
                ResumeRecord.candidate_name.ilike(like),
                ResumeRecord.predicted_role.ilike(like),
                ResumeRecord.candidate_email.ilike(like),
            )
        )

    query = query.order_by(ResumeRecord.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "records": [r.to_dict() for r in paginated.items],
        "total": paginated.total,
        "pages": paginated.pages,
        "current_page": page,
    })


@history_bp.route("/<int:record_id>", methods=["GET"])
@jwt_required()
def get_record(record_id: int):
    user_id = int(get_jwt_identity())
    record = ResumeRecord.query.filter_by(id=record_id, user_id=user_id).first()
    if not record:
        return jsonify({"error": "Record not found"}), 404
    return jsonify(record.to_dict())


@history_bp.route("/<int:record_id>", methods=["DELETE"])
@jwt_required()
def delete_record(record_id: int):
    user_id = int(get_jwt_identity())
    record = ResumeRecord.query.filter_by(id=record_id, user_id=user_id).first()
    if not record:
        return jsonify({"error": "Record not found"}), 404
    db.session.delete(record)
    db.session.commit()
    return jsonify({"message": "Record deleted"})


@history_bp.route("/public", methods=["GET"])
def get_public_history():
    """Recent analyses without auth (for demo / recruiter view)."""
    records = (
        ResumeRecord.query
        .filter_by(user_id=None)
        .order_by(ResumeRecord.created_at.desc())
        .limit(20)
        .all()
    )
    return jsonify({"records": [r.to_dict() for r in records]})
