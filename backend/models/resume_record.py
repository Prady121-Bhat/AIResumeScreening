"""
Resume analysis record — persists every ATS analysis result.
"""
from datetime import datetime
import json
from .database import db


class ResumeRecord(db.Model):
    __tablename__ = "resume_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    candidate_name = db.Column(db.String(120))
    candidate_email = db.Column(db.String(120))
    candidate_phone = db.Column(db.String(50))
    predicted_role = db.Column(db.String(100))
    confidence = db.Column(db.Float)
    ats_score = db.Column(db.Integer)
    matched_skills = db.Column(db.Text)   # JSON list
    missing_skills = db.Column(db.Text)   # JSON list
    strengths = db.Column(db.Text)        # JSON list
    weaknesses = db.Column(db.Text)       # JSON list
    suggestions = db.Column(db.Text)      # JSON list
    resume_summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # ------------------------------------------------------------------ helpers
    def set_json(self, field: str, value) -> None:
        setattr(self, field, json.dumps(value))

    def get_json(self, field: str):
        raw = getattr(self, field)
        return json.loads(raw) if raw else []

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "filename": self.filename,
            "candidate_name": self.candidate_name,
            "candidate_email": self.candidate_email,
            "candidate_phone": self.candidate_phone,
            "predicted_role": self.predicted_role,
            "confidence": self.confidence,
            "ats_score": self.ats_score,
            "matched_skills": self.get_json("matched_skills"),
            "missing_skills": self.get_json("missing_skills"),
            "strengths": self.get_json("strengths"),
            "weaknesses": self.get_json("weaknesses"),
            "suggestions": self.get_json("suggestions"),
            "resume_summary": self.resume_summary,
            "created_at": self.created_at.isoformat(),
        }
