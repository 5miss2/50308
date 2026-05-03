import random
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Book, BookPrice, QualityCheck, User

bp = Blueprint('books', __name__)

@bp.route('/scan', methods=['POST'])
@jwt_required()
def scan_book():
    data = request.get_json()
    isbn = data.get('isbn')
    
    if not isbn:
        return jsonify({'error': '请提供ISBN号'}), 400
    
    book = Book.query.filter_by(isbn=isbn).first()
    
    if book:
        book_price = BookPrice.query.filter_by(book_id=book.id).first()
        return jsonify({
            'book': book.to_dict(),
            'price': book_price.to_dict() if book_price else None,
            'exists': True
        }), 200
    
    return jsonify({
        'exists': False,
        'message': '书籍未找到，需要手动添加信息'
    }), 200

@bp.route('/estimate', methods=['POST'])
@jwt_required()
def estimate_price():
    data = request.get_json()
    isbn = data.get('isbn')
    original_price = data.get('original_price')
    condition = data.get('condition', 'good')
    
    if not isbn or not original_price:
        return jsonify({'error': '请提供ISBN号和原价'}), 400
    
    condition_rates = {
        'new': 0.8,
        'like_new': 0.6,
        'good': 0.4,
        'fair': 0.2,
        'poor': 0.1
    }
    
    rate = condition_rates.get(condition, 0.4)
    estimated_price = round(float(original_price) * rate, 2)
    
    return jsonify({
        'isbn': isbn,
        'original_price': original_price,
        'condition': condition,
        'estimated_price': estimated_price,
        'message': f'根据{condition}品相，估价为原价的{int(rate*100)}%'
    }), 200

@bp.route('/', methods=['GET'])
def get_books():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    category = request.args.get('category')
    status = request.args.get('status', 'available')
    keyword = request.args.get('keyword')
    
    query = Book.query
    
    if category:
        query = query.filter_by(category=category)
    
    if status:
        query = query.filter_by(status=status)
    
    if keyword:
        query = query.filter(
            (Book.title.like(f'%{keyword}%')) |
            (Book.author.like(f'%{keyword}%')) |
            (Book.publisher.like(f'%{keyword}%'))
        )
    
    pagination = query.order_by(Book.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    books = []
    for book in pagination.items:
        book_dict = book.to_dict()
        book_price = BookPrice.query.filter_by(book_id=book.id).first()
        if book_price:
            book_dict['price'] = book_price.final_price or book_price.estimated_price
        books.append(book_dict)
    
    return jsonify({
        'books': books,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    book = Book.query.get(book_id)
    
    if book is None:
        return jsonify({'error': '书籍不存在'}), 404
    
    book_dict = book.to_dict()
    book_price = BookPrice.query.filter_by(book_id=book.id).first()
    if book_price:
        book_dict['price_info'] = book_price.to_dict()
    
    quality_checks = QualityCheck.query.filter_by(book_id=book.id).order_by(QualityCheck.check_date.desc()).all()
    book_dict['quality_checks'] = [qc.to_dict() for qc in quality_checks]
    
    return jsonify(book_dict), 200

@bp.route('/', methods=['POST'])
@jwt_required()
def create_book():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.role not in ['admin', 'staff']:
        return jsonify({'error': '无权限操作'}), 403
    
    data = request.get_json()
    
    if Book.query.filter_by(isbn=data.get('isbn')).first():
        return jsonify({'error': '该ISBN的书籍已存在'}), 400
    
    book = Book(
        isbn=data.get('isbn'),
        title=data.get('title'),
        author=data.get('author'),
        publisher=data.get('publisher'),
        publish_date=data.get('publish_date'),
        description=data.get('description'),
        cover_image=data.get('cover_image'),
        category=data.get('category'),
        status=data.get('status', 'available')
    )
    
    db.session.add(book)
    db.session.commit()
    
    if data.get('original_price'):
        book_price = BookPrice(
            book_id=book.id,
            original_price=data.get('original_price'),
            estimated_price=data.get('estimated_price'),
            final_price=data.get('final_price'),
            quality_condition=data.get('quality_condition', 'good')
        )
        db.session.add(book_price)
        db.session.commit()
    
    return jsonify({
        'message': '书籍创建成功',
        'book': book.to_dict()
    }), 201

@bp.route('/<int:book_id>', methods=['PUT'])
@jwt_required()
def update_book(book_id):
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.role not in ['admin', 'staff']:
        return jsonify({'error': '无权限操作'}), 403
    
    book = Book.query.get(book_id)
    
    if book is None:
        return jsonify({'error': '书籍不存在'}), 404
    
    data = request.get_json()
    
    if data.get('title'):
        book.title = data.get('title')
    if data.get('author'):
        book.author = data.get('author')
    if data.get('publisher'):
        book.publisher = data.get('publisher')
    if data.get('publish_date'):
        book.publish_date = data.get('publish_date')
    if data.get('description'):
        book.description = data.get('description')
    if data.get('cover_image'):
        book.cover_image = data.get('cover_image')
    if data.get('category'):
        book.category = data.get('category')
    if data.get('status'):
        book.status = data.get('status')
    
    db.session.commit()
    
    if data.get('original_price') or data.get('estimated_price') or data.get('final_price'):
        book_price = BookPrice.query.filter_by(book_id=book.id).first()
        if not book_price:
            book_price = BookPrice(book_id=book.id)
            db.session.add(book_price)
        
        if data.get('original_price'):
            book_price.original_price = data.get('original_price')
        if data.get('estimated_price'):
            book_price.estimated_price = data.get('estimated_price')
        if data.get('final_price'):
            book_price.final_price = data.get('final_price')
        if data.get('quality_condition'):
            book_price.quality_condition = data.get('quality_condition')
        
        db.session.commit()
    
    return jsonify({
        'message': '书籍更新成功',
        'book': book.to_dict()
    }), 200

@bp.route('/<int:book_id>/quality-check', methods=['POST'])
@jwt_required()
def add_quality_check(book_id):
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.role not in ['admin', 'staff']:
        return jsonify({'error': '无权限操作'}), 403
    
    book = Book.query.get(book_id)
    
    if book is None:
        return jsonify({'error': '书籍不存在'}), 404
    
    data = request.get_json()
    
    quality_check = QualityCheck(
        book_id=book_id,
        checker_id=current_user_id,
        condition=data.get('condition', 'good'),
        notes=data.get('notes'),
        is_passed=data.get('is_passed', True)
    )
    
    db.session.add(quality_check)
    db.session.commit()
    
    return jsonify({
        'message': '质检记录添加成功',
        'quality_check': quality_check.to_dict()
    }), 201

@bp.route('/categories', methods=['GET'])
def get_categories():
    categories = db.session.query(Book.category).filter(Book.category.isnot(None)).distinct().all()
    category_list = [cat[0] for cat in categories if cat[0]]
    
    return jsonify({'categories': category_list}), 200
