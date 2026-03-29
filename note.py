from app import db
from datetime import datetime

class Note(db.Model):
    """Note model for personal knowledge base"""
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Note content
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    source_file = db.Column(db.String(255))  # Original file name if uploaded
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    category = db.Column(db.String(100))
    tags = db.Column(db.String(500))  # comma-separated
    is_favorite = db.Column(db.Boolean, default=False)
    
    # AI-generated content
    summary = db.Column(db.Text)
    key_points = db.Column(db.Text)  # JSON list
    flashcards = db.Column(db.Text)  # JSON list
    
    # PDF-specific fields for Chat with PDF feature
    page_content = db.Column(db.Text)  # JSON storing text by page: {"1": "text", "2": "text"}
    embeddings = db.Column(db.LargeBinary)  # Serialized embeddings vector
    is_indexed = db.Column(db.Boolean, default=False)  # Whether document is indexed for semantic search
    chat_history = db.Column(db.Text)  # JSON list of chat messages
    
    def to_dict(self):
        """Convert note to dictionary"""
        import json
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'source_file': self.source_file,
            'created_at': self.created_at.isoformat(),
            'category': self.category,
            'tags': self.tags,
            'is_favorite': self.is_favorite,
            'summary': self.summary,
            'key_points': json.loads(self.key_points) if self.key_points else [],
            'flashcards': json.loads(self.flashcards) if self.flashcards else [],
            'page_content': json.loads(self.page_content) if self.page_content else {},
            'is_indexed': self.is_indexed,
            'chat_history': json.loads(self.chat_history) if self.chat_history else []
        }
    
    def __repr__(self):
        return f'<Note {self.title}>'
