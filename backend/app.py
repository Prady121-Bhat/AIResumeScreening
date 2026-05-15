"""
AI Resume Screening — Flask Application Entry Point

Architecture:
  routes/     — HTTP route handlers (blueprints)
  services/   — Business logic (parsing, matching, prediction, reports)
  models/     — SQLAlchemy ORM models
  ml/         — Skill definitions, dataset generation
  utils/      — Security helpers

Run (development):
  python app.py

Run (production):
  gunicorn -w 4 -b 0.0.0.0:5000 app:app
"""
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import active_config
from models.database import db
from routes.analyze import analyze_bp
from routes.auth import auth_bp
from routes.history import history_bp
from routes.report import report_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(active_config)

    # ── Extensions ───────────────────────────────────────────────────────────
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)
    JWTManager(app)

    # ── Blueprints ───────────────────────────────────────────────────────────
    app.register_blueprint(analyze_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(report_bp)

    # ── Health check ─────────────────────────────────────────────────────────
    @app.route("/")
    def health():
        return jsonify({
            "status": "ok",
            "service": "AI Resume Screening API",
            "version": "2.0.0",
        })

    # ── Error handlers ───────────────────────────────────────────────────────
    @app.errorhandler(413)
    def file_too_large(e):
        return jsonify({"error": "File too large. Maximum size is 5 MB."}), 413

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error"}), 500

    # ── Create DB tables ─────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=active_config.DEBUG, host="0.0.0.0", port=5000)
