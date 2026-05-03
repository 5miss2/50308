import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Order, OrderItem, Book, BookPrice, User, PointsHistory

bp = Blueprint('orders', __name__)

def generate_order_number():
    return f'ORD{datetime.now().strftime("%Y%m%d%H%M%S")}{uuid.uuid4().hex[:6].upper()}'

@bp.route('/', methods=['GET'])
@jwt_required()
def get_orders():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    order_type = request.args.get('order_type')
    status = request.args.get('status')
    
    query = Order.query
    
    if user.role not in ['admin', 'staff']:
        query = query.filter_by(user_id=current_user_id)
    
    if order_type:
        query = query.filter_by(order_type=order_type)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    orders = []
    for order in pagination.items:
        order_dict = order.to_dict()
        order_items = OrderItem.query.filter_by(order_id=order.id).all()
        order_dict['items'] = []
        for item in order_items:
            item_dict = item.to_dict()
            book = Book.query.get(item.book_id)
            if book:
                item_dict['book'] = book.to_dict()
            order_dict['items'].append(item_dict)
        orders.append(order_dict)
    
    return jsonify({
        'orders': orders,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    order = Order.query.get(order_id)
    
    if order is None:
        return jsonify({'error': '订单不存在'}), 404
    
    if user.role not in ['admin', 'staff'] and order.user_id != current_user_id:
        return jsonify({'error': '无权限查看此订单'}), 403
    
    order_dict = order.to_dict()
    order_items = OrderItem.query.filter_by(order_id=order.id).all()
    order_dict['items'] = []
    for item in order_items:
        item_dict = item.to_dict()
        book = Book.query.get(item.book_id)
        if book:
            item_dict['book'] = book.to_dict()
        order_dict['items'].append(item_dict)
    
    points_history = PointsHistory.query.filter_by(order_id=order.id).first()
    if points_history:
        order_dict['points_used_info'] = points_history.to_dict()
    
    return jsonify(order_dict), 200

@bp.route('/recycle', methods=['POST'])
@jwt_required()
def create_recycle_order():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    books_data = data.get('books', [])
    shipping_address = data.get('shipping_address')
    
    if not books_data or len(books_data) == 0:
        return jsonify({'error': '请选择要回收的书籍'}), 400
    
    if not shipping_address or not shipping_address.strip():
        return jsonify({'error': '请填写收货地址'}), 400
    
    total_amount = 0
    order_items_data = []
    processed_books = []
    
    try:
        for book_data in books_data:
            book_id = book_data.get('book_id')
            isbn = book_data.get('isbn')
            estimated_price = book_data.get('estimated_price')
            original_price = book_data.get('original_price')
            condition = book_data.get('condition', 'good')
            
            book = None
            book_price = None
            
            if book_id:
                book = Book.query.get(book_id)
            
            if not book and isbn:
                book = Book.query.filter_by(isbn=isbn).first()
            
            if book:
                book_price = BookPrice.query.filter_by(book_id=book.id).first()
            
            if estimated_price is not None and estimated_price > 0:
                final_price = float(estimated_price)
            elif book_price and book_price.estimated_price:
                final_price = book_price.estimated_price
            elif book_price and book_price.original_price:
                final_price = book_price.original_price * 0.4
            elif original_price:
                final_price = float(original_price) * 0.4
            else:
                continue
            
            if not book:
                if not isbn:
                    continue
                
                book = Book(
                    isbn=isbn,
                    title=book_data.get('title', '未知书籍'),
                    author=book_data.get('author'),
                    publisher=book_data.get('publisher'),
                    publish_date=book_data.get('publish_date'),
                    category=book_data.get('category'),
                    status='pending'
                )
                db.session.add(book)
                db.session.flush()
                
                book_price = BookPrice(
                    book_id=book.id,
                    original_price=original_price or final_price,
                    estimated_price=final_price,
                    quality_condition=condition
                )
                db.session.add(book_price)
            
            if book and not book_price:
                book_price = BookPrice(
                    book_id=book.id,
                    original_price=original_price or final_price,
                    estimated_price=final_price,
                    quality_condition=condition
                )
                db.session.add(book_price)
            
            total_amount += final_price
            order_items_data.append({
                'book_id': book.id,
                'price': final_price
            })
            processed_books.append(book)
        
        if not order_items_data:
            db.session.rollback()
            return jsonify({'error': '没有有效的书籍可以回收'}), 400
        
        order_number = generate_order_number()
        
        order = Order(
            order_number=order_number,
            user_id=current_user_id,
            order_type='recycle',
            status='pending',
            total_amount=round(total_amount, 2),
            shipping_address=shipping_address.strip()
        )
        
        db.session.add(order)
        db.session.flush()
        
        for item_data in order_items_data:
            order_item = OrderItem(
                order_id=order.id,
                book_id=item_data['book_id'],
                price=item_data['price']
            )
            db.session.add(order_item)
        
        db.session.commit()
        
        order_dict = order.to_dict()
        order_dict['items'] = []
        order_items = OrderItem.query.filter_by(order_id=order.id).all()
        for item in order_items:
            item_dict = item.to_dict()
            book = Book.query.get(item.book_id)
            if book:
                item_dict['book'] = book.to_dict()
            order_dict['items'].append(item_dict)
        
        return jsonify({
            'message': '回收订单创建成功',
            'order': order_dict
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建订单失败: {str(e)}'}), 500

@bp.route('/purchase', methods=['POST'])
@jwt_required()
def create_purchase_order():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    data = request.get_json()
    books_data = data.get('books', [])
    points_used = data.get('points_used', 0)
    shipping_address = data.get('shipping_address')
    
    if not books_data:
        return jsonify({'error': '请选择要购买的书籍'}), 400
    
    if points_used > user.points:
        return jsonify({'error': '积分不足'}), 400
    
    total_amount = 0
    order_items = []
    
    for book_data in books_data:
        book = Book.query.get(book_data.get('book_id'))
        if book and book.status == 'available':
            book_price = BookPrice.query.filter_by(book_id=book.id).first()
            if book_price and book_price.final_price:
                final_price = book_price.final_price
                total_amount += final_price
                
                order_items.append({
                    'book_id': book.id,
                    'price': final_price
                })
                
                book.status = 'sold'
    
    points_deduction = points_used * 0.01
    final_amount = max(0, total_amount - points_deduction)
    
    order_number = generate_order_number()
    
    order = Order(
        order_number=order_number,
        user_id=current_user_id,
        order_type='purchase',
        status='pending',
        total_amount=total_amount,
        points_used=points_used,
        final_amount=final_amount,
        shipping_address=shipping_address
    )
    
    db.session.add(order)
    
    if points_used > 0:
        user.points -= points_used
        points_history = PointsHistory(
            user_id=current_user_id,
            points=-points_used,
            type='deduction',
            description='购买商品积分抵扣',
            order_id=order.id
        )
        db.session.add(points_history)
    
    db.session.commit()
    
    for item in order_items:
        order_item = OrderItem(
            order_id=order.id,
            book_id=item['book_id'],
            price=item['price']
        )
        db.session.add(order_item)
    
    db.session.commit()
    
    return jsonify({
        'message': '购买订单创建成功',
        'order': order.to_dict()
    }), 201

@bp.route('/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(order_id):
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.role not in ['admin', 'staff']:
        return jsonify({'error': '无权限操作'}), 403
    
    order = Order.query.get(order_id)
    
    if order is None:
        return jsonify({'error': '订单不存在'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    
    valid_statuses = ['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'completed', 'cancelled']
    if new_status not in valid_statuses:
        return jsonify({'error': '无效的订单状态'}), 400
    
    order.status = new_status
    
    if new_status == 'completed' and order.order_type == 'recycle':
        points_earned = int(order.total_amount * 10)
        user = User.query.get(order.user_id)
        user.points += points_earned
        
        points_history = PointsHistory(
            user_id=order.user_id,
            points=points_earned,
            type='earn',
            description='回收书籍获得积分',
            order_id=order.id
        )
        db.session.add(points_history)
    
    db.session.commit()
    
    return jsonify({
        'message': '订单状态更新成功',
        'order': order.to_dict()
    }), 200

@bp.route('/<int:order_id>/shipping', methods=['PUT'])
@jwt_required()
def update_shipping_info(order_id):
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.role not in ['admin', 'staff']:
        return jsonify({'error': '无权限操作'}), 403
    
    order = Order.query.get(order_id)
    
    if order is None:
        return jsonify({'error': '订单不存在'}), 404
    
    data = request.get_json()
    
    if data.get('shipping_company'):
        order.shipping_company = data.get('shipping_company')
    if data.get('tracking_number'):
        order.tracking_number = data.get('tracking_number')
    
    if data.get('shipping_company') and data.get('tracking_number'):
        order.status = 'shipped'
    
    db.session.commit()
    
    return jsonify({
        'message': '物流信息更新成功',
        'order': order.to_dict()
    }), 200

@bp.route('/stats', methods=['GET'])
@jwt_required()
def get_order_stats():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.role not in ['admin', 'staff']:
        return jsonify({'error': '无权限操作'}), 403
    
    total_orders = Order.query.count()
    recycle_orders = Order.query.filter_by(order_type='recycle').count()
    purchase_orders = Order.query.filter_by(order_type='purchase').count()
    
    pending_orders = Order.query.filter_by(status='pending').count()
    processing_orders = Order.query.filter_by(status='processing').count()
    completed_orders = Order.query.filter_by(status='completed').count()
    
    return jsonify({
        'total_orders': total_orders,
        'recycle_orders': recycle_orders,
        'purchase_orders': purchase_orders,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'completed_orders': completed_orders
    }), 200
