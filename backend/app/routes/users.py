from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, PointsHistory, Order, OrderItem

bp = Blueprint('users', __name__)

@bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify(user.to_dict()), 200

@bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if data.get('phone'):
        user.phone = data.get('phone')
    
    if data.get('password'):
        user.set_password(data.get('password'))
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功',
        'user': user.to_dict()
    }), 200

@bp.route('/points', methods=['GET'])
@jwt_required()
def get_points():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify({
        'points': user.points,
        'points_value': user.points * 0.01
    }), 200

@bp.route('/points-history', methods=['GET'])
@jwt_required()
def get_points_history():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify({'error': '用户不存在'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    type_filter = request.args.get('type')
    
    query = PointsHistory.query.filter_by(user_id=current_user_id)
    
    if type_filter:
        query = query.filter_by(type=type_filter)
    
    pagination = query.order_by(PointsHistory.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    history_list = [ph.to_dict() for ph in pagination.items]
    
    return jsonify({
        'history': history_list,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@bp.route('/orders', methods=['GET'])
@jwt_required()
def get_user_orders():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify({'error': '用户不存在'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    order_type = request.args.get('order_type')
    status = request.args.get('status')
    
    query = Order.query.filter_by(user_id=current_user_id)
    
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
        order_dict['items_count'] = len(order_items)
        orders.append(order_dict)
    
    return jsonify({
        'orders': orders,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@bp.route('/stats', methods=['GET'])
@jwt_required()
def get_user_stats():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify({'error': '用户不存在'}), 404
    
    total_orders = Order.query.filter_by(user_id=current_user_id).count()
    recycle_orders = Order.query.filter_by(user_id=current_user_id, order_type='recycle').count()
    purchase_orders = Order.query.filter_by(user_id=current_user_id, order_type='purchase').count()
    
    completed_recycle_orders = Order.query.filter_by(
        user_id=current_user_id, 
        order_type='recycle', 
        status='completed'
    ).all()
    
    total_recycle_amount = sum(order.total_amount for order in completed_recycle_orders)
    
    return jsonify({
        'total_orders': total_orders,
        'recycle_orders': recycle_orders,
        'purchase_orders': purchase_orders,
        'points': user.points,
        'total_recycle_amount': total_recycle_amount
    }), 200

@bp.route('/', methods=['GET'])
@jwt_required()
def get_all_users():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.role not in ['admin', 'staff']:
        return jsonify({'error': '无权限操作'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    role = request.args.get('role')
    
    query = User.query
    
    if role:
        query = query.filter_by(role=role)
    
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    users = [user.to_dict() for user in pagination.items]
    
    return jsonify({
        'users': users,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@bp.route('/<int:user_id>/role', methods=['PUT'])
@jwt_required()
def update_user_role(user_id):
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    if current_user.role != 'admin':
        return jsonify({'error': '无权限操作'}), 403
    
    user = User.query.get(user_id)
    
    if user is None:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    new_role = data.get('role')
    
    valid_roles = ['user', 'staff', 'admin']
    if new_role not in valid_roles:
        return jsonify({'error': '无效的角色'}), 400
    
    user.role = new_role
    db.session.commit()
    
    return jsonify({
        'message': '用户角色更新成功',
        'user': user.to_dict()
    }), 200
