from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    phone = db.Column(db.String(20))
    points = db.Column(db.Integer, default=0)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'points': self.points,
            'role': self.role,
            'created_at': self.created_at.isoformat()
        }

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100))
    publisher = db.Column(db.String(100))
    publish_date = db.Column(db.String(20))
    description = db.Column(db.Text)
    cover_image = db.Column(db.String(500))
    category = db.Column(db.String(50))
    status = db.Column(db.String(20), default='available')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'publisher': self.publisher,
            'publish_date': self.publish_date,
            'description': self.description,
            'cover_image': self.cover_image,
            'category': self.category,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

class BookPrice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    original_price = db.Column(db.Float, nullable=False)
    estimated_price = db.Column(db.Float)
    final_price = db.Column(db.Float)
    quality_condition = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    book = db.relationship('Book', backref=db.backref('prices', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'book_id': self.book_id,
            'original_price': self.original_price,
            'estimated_price': self.estimated_price,
            'final_price': self.final_price,
            'quality_condition': self.quality_condition,
            'created_at': self.created_at.isoformat()
        }

class QualityCheck(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    checker_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    condition = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text)
    check_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_passed = db.Column(db.Boolean, default=False)
    
    book = db.relationship('Book', backref=db.backref('quality_checks', lazy=True))
    checker = db.relationship('User', backref=db.backref('quality_checks', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'book_id': self.book_id,
            'checker_id': self.checker_id,
            'condition': self.condition,
            'notes': self.notes,
            'check_date': self.check_date.isoformat(),
            'is_passed': self.is_passed
        }

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    order_type = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='pending')
    total_amount = db.Column(db.Float, default=0)
    points_used = db.Column(db.Integer, default=0)
    final_amount = db.Column(db.Float, default=0)
    shipping_address = db.Column(db.String(500))
    shipping_company = db.Column(db.String(100))
    tracking_number = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('orders', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_number': self.order_number,
            'user_id': self.user_id,
            'order_type': self.order_type,
            'status': self.status,
            'total_amount': self.total_amount,
            'points_used': self.points_used,
            'final_amount': self.final_amount,
            'shipping_address': self.shipping_address,
            'shipping_company': self.shipping_company,
            'tracking_number': self.tracking_number,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    order = db.relationship('Order', backref=db.backref('items', lazy=True))
    book = db.relationship('Book', backref=db.backref('order_items', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'book_id': self.book_id,
            'price': self.price,
            'quantity': self.quantity,
            'created_at': self.created_at.isoformat()
        }

class PointsHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    points = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    description = db.Column(db.String(200))
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('points_history', lazy=True))
    order = db.relationship('Order', backref=db.backref('points_history', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'points': self.points,
            'type': self.type,
            'description': self.description,
            'order_id': self.order_id,
            'created_at': self.created_at.isoformat()
        }
