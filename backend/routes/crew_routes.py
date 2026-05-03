from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid
from extensions import db
from models import Crew, Vessel

crew_bp = Blueprint('crew', __name__)

def generate_crew_number():
    return f"CR{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:4].upper()}"

@crew_bp.route('/', methods=['GET'])
def get_crews():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    vessel_id = request.args.get('vessel_id', type=int)
    status = request.args.get('status')
    keyword = request.args.get('keyword')
    
    query = Crew.query
    
    if vessel_id:
        query = query.filter(Crew.vessel_id == vessel_id)
    if status:
        query = query.filter(Crew.status == status)
    if keyword:
        query = query.filter(
            db.or_(
                Crew.name.contains(keyword),
                Crew.id_card.contains(keyword),
                Crew.crew_number.contains(keyword)
            )
        )
    
    pagination = query.order_by(Crew.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    crews = []
    for c in pagination.items:
        vessel = Vessel.query.get(c.vessel_id) if c.vessel_id else None
        crews.append({
            'id': c.id,
            'vessel_id': c.vessel_id,
            'vessel_name': vessel.vessel_name if vessel else None,
            'name': c.name,
            'id_card': c.id_card,
            'crew_number': c.crew_number,
            'position': c.position,
            'phone': c.phone,
            'certificate_number': c.certificate_number,
            'certificate_validity': c.certificate_validity.isoformat() if c.certificate_validity else None,
            'status': c.status,
            'is_verified': c.is_verified,
            'verified_at': c.verified_at.isoformat() if c.verified_at else None,
            'verified_by': c.verified_by,
            'created_at': c.created_at.isoformat() if c.created_at else None
        })
    
    return jsonify({
        'crews': crews,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@crew_bp.route('/<int:crew_id>', methods=['GET'])
def get_crew(crew_id):
    crew = Crew.query.get_or_404(crew_id)
    vessel = Vessel.query.get(crew.vessel_id) if crew.vessel_id else None
    
    return jsonify({
        'id': crew.id,
        'vessel_id': crew.vessel_id,
        'vessel_name': vessel.vessel_name if vessel else None,
        'name': crew.name,
        'id_card': crew.id_card,
        'crew_number': crew.crew_number,
        'position': crew.position,
        'phone': crew.phone,
        'certificate_number': crew.certificate_number,
        'certificate_validity': crew.certificate_validity.isoformat() if crew.certificate_validity else None,
        'status': crew.status,
        'is_verified': crew.is_verified,
        'verified_at': crew.verified_at.isoformat() if crew.verified_at else None,
        'verified_by': crew.verified_by,
        'created_at': crew.created_at.isoformat() if crew.created_at else None
    })

@crew_bp.route('/', methods=['POST'])
def create_crew():
    data = request.get_json()
    
    if data.get('id_card'):
        existing = Crew.query.filter_by(id_card=data['id_card']).first()
        if existing:
            return jsonify({'message': '身份证号已存在'}), 400
    
    crew = Crew(
        vessel_id=data.get('vessel_id'),
        name=data.get('name'),
        id_card=data.get('id_card'),
        crew_number=data.get('crew_number', generate_crew_number()),
        position=data.get('position'),
        phone=data.get('phone'),
        certificate_number=data.get('certificate_number'),
        status=data.get('status', 'active'),
        is_verified=False
    )
    
    if data.get('certificate_validity'):
        crew.certificate_validity = datetime.fromisoformat(data['certificate_validity']).date()
    
    db.session.add(crew)
    db.session.commit()
    
    return jsonify({
        'message': '船员信息创建成功',
        'crew_id': crew.id,
        'crew_number': crew.crew_number
    }), 201

@crew_bp.route('/<int:crew_id>', methods=['PUT'])
def update_crew(crew_id):
    crew = Crew.query.get_or_404(crew_id)
    data = request.get_json()
    
    crew.vessel_id = data.get('vessel_id', crew.vessel_id)
    crew.name = data.get('name', crew.name)
    crew.position = data.get('position', crew.position)
    crew.phone = data.get('phone', crew.phone)
    crew.certificate_number = data.get('certificate_number', crew.certificate_number)
    crew.status = data.get('status', crew.status)
    
    if data.get('certificate_validity'):
        crew.certificate_validity = datetime.fromisoformat(data['certificate_validity']).date()
    
    db.session.commit()
    
    return jsonify({'message': '船员信息更新成功'})

@crew_bp.route('/<int:crew_id>/verify', methods=['POST'])
def verify_crew(crew_id):
    crew = Crew.query.get_or_404(crew_id)
    data = request.get_json()
    
    if crew.is_verified:
        return jsonify({'message': '该船员信息已经核实过'}), 400
    
    crew.is_verified = True
    crew.verified_at = datetime.utcnow()
    crew.verified_by = data.get('verified_by', '系统管理员')
    
    db.session.commit()
    
    return jsonify({'message': '船员信息已核实'})

@crew_bp.route('/<int:crew_id>', methods=['DELETE'])
def delete_crew(crew_id):
    crew = Crew.query.get_or_404(crew_id)
    
    crew.status = 'inactive'
    db.session.commit()
    
    return jsonify({'message': '船员信息已停用'})

@crew_bp.route('/verify-batch', methods=['POST'])
def verify_batch():
    data = request.get_json()
    crew_ids = data.get('crew_ids', [])
    verified_by = data.get('verified_by', '系统管理员')
    
    if not crew_ids:
        return jsonify({'message': '请选择要核实的船员'}), 400
    
    verified_count = 0
    already_verified_count = 0
    
    for crew_id in crew_ids:
        crew = Crew.query.get(crew_id)
        if crew:
            if crew.is_verified:
                already_verified_count += 1
            else:
                crew.is_verified = True
                crew.verified_at = datetime.utcnow()
                crew.verified_by = verified_by
                verified_count += 1
    
    db.session.commit()
    
    if verified_count > 0:
        message = f'已核实 {verified_count} 名船员信息'
        if already_verified_count > 0:
            message += f'（{already_verified_count} 名已核实，跳过）'
    else:
        message = '所选船员全部已核实'
    
    return jsonify({
        'message': message,
        'verified_count': verified_count,
        'already_verified_count': already_verified_count,
        'total_requested': len(crew_ids)
    })

@crew_bp.route('/statistics', methods=['GET'])
def get_crew_statistics():
    total = Crew.query.count()
    active = Crew.query.filter_by(status='active').count()
    verified = Crew.query.filter_by(is_verified=True).count()
    unverified = Crew.query.filter_by(is_verified=False).count()
    
    return jsonify({
        'total': total,
        'active': active,
        'verified': verified,
        'unverified': unverified
    })
