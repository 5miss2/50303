from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid
from extensions import db
from models import Vessel

vessel_bp = Blueprint('vessels', __name__)

def generate_vessel_number():
    return f"VS{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:4].upper()}"

@vessel_bp.route('/', methods=['GET'])
def get_vessels():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')
    keyword = request.args.get('keyword')
    
    query = Vessel.query
    
    if status:
        query = query.filter(Vessel.status == status)
    if keyword:
        query = query.filter(
            db.or_(
                Vessel.vessel_name.contains(keyword),
                Vessel.vessel_number.contains(keyword),
                Vessel.owner_name.contains(keyword)
            )
        )
    
    pagination = query.order_by(Vessel.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    vessels = []
    for v in pagination.items:
        vessels.append({
            'id': v.id,
            'vessel_number': v.vessel_number,
            'vessel_name': v.vessel_name,
            'owner_name': v.owner_name,
            'owner_id_card': v.owner_id_card,
            'contact_phone': v.contact_phone,
            'vessel_type': v.vessel_type,
            'length': v.length,
            'width': v.width,
            'tonnage': v.tonnage,
            'horsepower': v.horsepower,
            'registration_date': v.registration_date.isoformat() if v.registration_date else None,
            'expiration_date': v.expiration_date.isoformat() if v.expiration_date else None,
            'status': v.status,
            'qr_code': v.qr_code,
            'created_at': v.created_at.isoformat() if v.created_at else None
        })
    
    return jsonify({
        'vessels': vessels,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@vessel_bp.route('/<int:vessel_id>', methods=['GET'])
def get_vessel(vessel_id):
    vessel = Vessel.query.get_or_404(vessel_id)
    return jsonify({
        'id': vessel.id,
        'vessel_number': vessel.vessel_number,
        'vessel_name': vessel.vessel_name,
        'owner_name': vessel.owner_name,
        'owner_id_card': vessel.owner_id_card,
        'contact_phone': vessel.contact_phone,
        'vessel_type': vessel.vessel_type,
        'length': vessel.length,
        'width': vessel.width,
        'tonnage': vessel.tonnage,
        'horsepower': vessel.horsepower,
        'registration_date': vessel.registration_date.isoformat() if vessel.registration_date else None,
        'expiration_date': vessel.expiration_date.isoformat() if vessel.expiration_date else None,
        'status': vessel.status,
        'qr_code': vessel.qr_code,
        'created_at': vessel.created_at.isoformat() if vessel.created_at else None
    })

@vessel_bp.route('/', methods=['POST'])
def create_vessel():
    data = request.get_json()
    
    if Vessel.query.filter_by(vessel_number=data.get('vessel_number')).first():
        return jsonify({'message': '渔船编号已存在'}), 400
    
    vessel = Vessel(
        vessel_number=data.get('vessel_number', generate_vessel_number()),
        vessel_name=data.get('vessel_name'),
        owner_name=data.get('owner_name'),
        owner_id_card=data.get('owner_id_card'),
        contact_phone=data.get('contact_phone'),
        vessel_type=data.get('vessel_type'),
        length=data.get('length'),
        width=data.get('width'),
        tonnage=data.get('tonnage'),
        horsepower=data.get('horsepower'),
        status=data.get('status', 'active')
    )
    
    if data.get('registration_date'):
        vessel.registration_date = datetime.fromisoformat(data['registration_date'])
    if data.get('expiration_date'):
        vessel.expiration_date = datetime.fromisoformat(data['expiration_date'])
    
    db.session.add(vessel)
    db.session.commit()
    
    return jsonify({
        'message': '渔船档案创建成功',
        'vessel_id': vessel.id,
        'vessel_number': vessel.vessel_number
    }), 201

@vessel_bp.route('/<int:vessel_id>', methods=['PUT'])
def update_vessel(vessel_id):
    vessel = Vessel.query.get_or_404(vessel_id)
    data = request.get_json()
    
    vessel.vessel_name = data.get('vessel_name', vessel.vessel_name)
    vessel.owner_name = data.get('owner_name', vessel.owner_name)
    vessel.owner_id_card = data.get('owner_id_card', vessel.owner_id_card)
    vessel.contact_phone = data.get('contact_phone', vessel.contact_phone)
    vessel.vessel_type = data.get('vessel_type', vessel.vessel_type)
    vessel.length = data.get('length', vessel.length)
    vessel.width = data.get('width', vessel.width)
    vessel.tonnage = data.get('tonnage', vessel.tonnage)
    vessel.horsepower = data.get('horsepower', vessel.horsepower)
    vessel.status = data.get('status', vessel.status)
    
    if data.get('registration_date'):
        vessel.registration_date = datetime.fromisoformat(data['registration_date'])
    if data.get('expiration_date'):
        vessel.expiration_date = datetime.fromisoformat(data['expiration_date'])
    
    db.session.commit()
    
    return jsonify({'message': '渔船档案更新成功'})

@vessel_bp.route('/<int:vessel_id>', methods=['DELETE'])
def delete_vessel(vessel_id):
    vessel = Vessel.query.get_or_404(vessel_id)
    
    vessel.status = 'inactive'
    db.session.commit()
    
    return jsonify({'message': '渔船档案已停用'})

@vessel_bp.route('/statistics', methods=['GET'])
def get_vessel_statistics():
    total = Vessel.query.count()
    active = Vessel.query.filter_by(status='active').count()
    inactive = Vessel.query.filter_by(status='inactive').count()
    
    type_stats = db.session.query(
        Vessel.vessel_type,
        db.func.count(Vessel.id).label('count')
    ).filter(Vessel.vessel_type.isnot(None)).group_by(Vessel.vessel_type).all()
    
    type_distribution = [{'type': t[0], 'count': t[1]} for t in type_stats]
    
    return jsonify({
        'total': total,
        'active': active,
        'inactive': inactive,
        'type_distribution': type_distribution
    })
