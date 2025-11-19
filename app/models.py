from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class Project(db.Model):
    """Модель проекта"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    subject = db.Column(db.String(255), nullable=False)
    deadline = db.Column(db.DateTime, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tasks = db.relationship('Task', backref='project', lazy=True, cascade='all, delete-orphan')
    chat_messages = db.relationship('ChatMessage', backref='project', lazy=True, cascade='all, delete-orphan')
    reminders = db.relationship('Reminder', backref='project', lazy=True, cascade='all, delete-orphan')
    files = db.relationship('ProjectFile', backref='project', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'subject': self.subject,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'tasks_count': len(self.tasks),
            'completed_tasks': sum(1 for t in self.tasks if t.completed),
            'messages_count': len(self.chat_messages),
        }


class Task(db.Model):
    """Модель задачи проекта"""
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    completed = db.Column(db.Boolean, default=False)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'title': self.title,
            'description': self.description,
            'completed': self.completed,
            'order': self.order,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class ChatMessage(db.Model):
    """Модель сообщения в чате"""
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    sender = db.Column(db.String(50), nullable=False)  # 'student' или 'bot'
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'sender': self.sender,
            'message': self.message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Reminder(db.Model):
    """Модель напоминания"""
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    reminder_type = db.Column(db.String(50), nullable=False)  # 'deadline', 'task', 'custom'
    message = db.Column(db.Text)
    trigger_date = db.Column(db.DateTime, nullable=False)
    sent = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'reminder_type': self.reminder_type,
            'message': self.message,
            'trigger_date': self.trigger_date.isoformat() if self.trigger_date else None,
            'sent': self.sent,
        }


class ProjectFile(db.Model):
    """Модель файла проекта"""
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50))  # 'docx', 'pdf', 'image', etc.
    file_size = db.Column(db.Integer)
    file_path = db.Column(db.String(500))
    comments = db.Column(db.Text)  # JSON with comments
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_comments(self):
        """Get comments as list"""
        if self.comments:
            return json.loads(self.comments)
        return []
    
    def add_comment(self, comment):
        """Add comment"""
        comments = self.get_comments()
        comments.append({
            'text': comment,
            'timestamp': datetime.utcnow().isoformat()
        })
        self.comments = json.dumps(comments)
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'comments': self.get_comments(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
