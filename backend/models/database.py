"""
Shared SQLAlchemy instance — imported by all models.
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
