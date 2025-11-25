from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
db = SQLAlchemy()
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_access = db.Column(db.DateTime, nullable=True)
    access_count = db.Column(db.Integer, default=0)
    def __repr__(self):
        return f'<User {self.name}>'
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'last_access': self.last_access.strftime('%Y-%m-%d %H:%M:%S') if self.last_access else None,
            'access_count': self.access_count
        }
class AccessLog(db.Model):
    __tablename__ = 'access_logs'
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    user_name = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), nullable=False)
    confidence = db.Column(db.Float, nullable=True)
    def __repr__(self):
        return f'<AccessLog {self.user_name} - {self.status}>'
    def to_dict(self):
        user_status = 'Unknown'
        if self.user_name and self.user_name != 'Unknown':
            user_status = 'Known'
        return {
            'id': self.id,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'user_name': self.user_name or 'Unknown',
            'user_status': user_status,
            'status': self.status,
            'confidence': f'{self.confidence:.2%}' if self.confidence else 'N/A',
            'confidence_value': self.confidence if self.confidence else 0.0
        }
def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
