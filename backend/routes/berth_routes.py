from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid
from extensions import db
from models import Berth, BerthAssignment, Vessel, PortReport

berth_bp = Blueprint('berths', __name__)

def generate_assignment_number():
    return f"BA{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"

@berth_bp.route('/', methods=['GET'])
def get_berths():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')
    keyword = request.args.get('keyword')
    
    query = Berth.query
    
    if status:
        query = query.filter(Berth.status == status)
    if keyword:
        query = query.filter(
            db.or_(
                Berth.berth_number.contains(keyword),
                Berth.berth_name.contains(keyword),
                Berth.location.contains(keyword)
            )
        )
    
    pagination = query.order_by(Berth.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    berths = []
    for b in pagination.items:
        current_vessel = Vessel.query.get(b.current_vessel_id) if b.current_vessel_id else None
        berths.append({
            'id': b.id,
            'berth_number': b.berth_number,
            'berth_name': b.berth_name,
            'location': b.location,
            'length': b.length,
            'width': b.width,
            'max_tonnage': b.max_tonnage,
            'status': b.status,
            'current_vessel_id': b.current_vessel_id,
            'current_vessel_name': current_vessel.vessel_name if current_vessel else None,
            'current_vessel_number': current_vessel.vessel_number if current_vessel else None,
            'notes': b.notes,
            'created_at': b.created_at.isoformat() if b.created_at else None
        })
    
    return jsonify({
        'berths': berths,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@berth_bp.route('/<int:berth_id>', methods=['GET'])
def get_berth(berth_id):
    berth = Berth.query.get_or_404(berth_id)
    current_vessel = Vessel.query.get(berth.current_vessel_id) if berth.current_vessel_id else None
    
    return jsonify({
        'id': berth.id,
        'berth_number': berth.berth_number,
        'berth_name': berth.berth_name,
        'location': berth.location,
        'length': berth.length,
        'width': berth.width,
        'max_tonnage': berth.max_tonnage,
        'status': berth.status,
        'current_vessel_id': berth.current_vessel_id,
        'current_vessel_name': current_vessel.vessel_name if current_vessel else None,
        'current_vessel_number': current_vessel.vessel_number if current_vessel else None,
        'notes': berth.notes,
        'created_at': berth.created_at.isoformat() if berth.created_at else None
    })

@berth_bp.route('/', methods=['POST'])
def create_berth():
    data = request.get_json()
    
    if Berth.query.filter_by(berth_number=data.get('berth_number')).first():
        return jsonify({'message': '泊位编号已存在'}), 400
    
    berth = Berth(
        berth_number=data.get('berth_number'),
        berth_name=data.get('berth_name'),
        location=data.get('location'),
        length=data.get('length'),
        width=data.get('width'),
        max_tonnage=data.get('max_tonnage'),
        status=data.get('status', 'available'),
        notes=data.get('notes')
    )
    
    db.session.add(berth)
    db.session.commit()
    
    return jsonify({
        'message': '泊位创建成功',
        'berth_id': berth.id,
        'berth_number': berth.berth_number
    }), 201

@berth_bp.route('/<int:berth_id>', methods=['PUT'])
def update_berth(berth_id):
    berth = Berth.query.get_or_404(berth_id)
    data = request.get_json()
    
    berth.berth_name = data.get('berth_name', berth.berth_name)
    berth.location = data.get('location', berth.location)
    berth.length = data.get('length', berth.length)
    berth.width = data.get('width', berth.width)
    berth.max_tonnage = data.get('max_tonnage', berth.max_tonnage)
    berth.status = data.get('status', berth.status)
    berth.notes = data.get('notes', berth.notes)
    
    db.session.commit()
    
    return jsonify({'message': '泊位信息更新成功'})

@berth_bp.route('/assignments', methods=['GET'])
def get_assignments():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')
    berth_id = request.args.get('berth_id', type=int)
    vessel_id = request.args.get('vessel_id', type=int)
    
    query = BerthAssignment.query
    
    if status:
        query = query.filter(BerthAssignment.status == status)
    if berth_id:
        query = query.filter(BerthAssignment.berth_id == berth_id)
    if vessel_id:
        query = query.filter(BerthAssignment.vessel_id == vessel_id)
    
    pagination = query.order_by(BerthAssignment.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    assignments = []
    for a in pagination.items:
        berth = Berth.query.get(a.berth_id)
        vessel = Vessel.query.get(a.vessel_id)
        report = PortReport.query.get(a.report_id) if a.report_id else None
        
        assignments.append({
            'id': a.id,
            'assignment_number': a.assignment_number,
            'berth_id': a.berth_id,
            'berth_number': berth.berth_number if berth else None,
            'berth_name': berth.berth_name if berth else None,
            'vessel_id': a.vessel_id,
            'vessel_name': vessel.vessel_name if vessel else None,
            'vessel_number': vessel.vessel_number if vessel else None,
            'report_id': a.report_id,
            'report_number': report.report_number if report else None,
            'assigned_by': a.assigned_by,
            'assigned_at': a.assigned_at.isoformat() if a.assigned_at else None,
            'expected_start': a.expected_start.isoformat() if a.expected_start else None,
            'expected_end': a.expected_end.isoformat() if a.expected_end else None,
            'actual_start': a.actual_start.isoformat() if a.actual_start else None,
            'actual_end': a.actual_end.isoformat() if a.actual_end else None,
            'status': a.status,
            'notes': a.notes,
            'created_at': a.created_at.isoformat() if a.created_at else None
        })
    
    return jsonify({
        'assignments': assignments,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@berth_bp.route('/assign', methods=['POST'])
def assign_berth():
    data = request.get_json()
    
    berth = Berth.query.get(data.get('berth_id'))
    if not berth:
        return jsonify({'message': '泊位不存在'}), 404
    
    if berth.status == 'occupied':
        return jsonify({'message': '该泊位已被占用'}), 400
    
    vessel = Vessel.query.get(data.get('vessel_id'))
    if not vessel:
        return jsonify({'message': '渔船不存在'}), 404
    
    if berth.max_tonnage and vessel.tonnage and vessel.tonnage > berth.max_tonnage:
        return jsonify({'message': '渔船吨位超过泊位最大限制'}), 400
    
    assignment = BerthAssignment(
        assignment_number=generate_assignment_number(),
        berth_id=berth.id,
        vessel_id=vessel.id,
        report_id=data.get('report_id'),
        assigned_by=data.get('assigned_by', '系统管理员'),
        assigned_at=datetime.utcnow(),
        status='scheduled',
        notes=data.get('notes')
    )
    
    if data.get('expected_start'):
        assignment.expected_start = datetime.fromisoformat(data['expected_start'])
    if data.get('expected_end'):
        assignment.expected_end = datetime.fromisoformat(data['expected_end'])
    
    berth.status = 'occupied'
    berth.current_vessel_id = vessel.id
    
    db.session.add(assignment)
    db.session.commit()
    
    return jsonify({
        'message': '泊位调度成功',
        'assignment_id': assignment.id,
        'assignment_number': assignment.assignment_number
    }), 201

@berth_bp.route('/assignments/<int:assignment_id>/start', methods=['POST'])
def start_assignment(assignment_id):
    assignment = BerthAssignment.query.get_or_404(assignment_id)
    
    if assignment.status != 'scheduled':
        return jsonify({'message': '只能开始状态为已调度的泊位分配'}), 400
    
    assignment.status = 'active'
    assignment.actual_start = datetime.utcnow()
    
    berth = Berth.query.get(assignment.berth_id)
    if berth:
        berth.status = 'occupied'
    
    db.session.commit()
    
    return jsonify({'message': '泊位使用已开始'})

@berth_bp.route('/assignments/<int:assignment_id>/end', methods=['POST'])
def end_assignment(assignment_id):
    assignment = BerthAssignment.query.get_or_404(assignment_id)
    
    if assignment.status != 'active':
        return jsonify({'message': '只能结束状态为使用中的泊位分配'}), 400
    
    assignment.status = 'completed'
    assignment.actual_end = datetime.utcnow()
    
    berth = Berth.query.get(assignment.berth_id)
    if berth:
        berth.status = 'available'
        berth.current_vessel_id = None
    
    db.session.commit()
    
    return jsonify({'message': '泊位使用已结束'})

@berth_bp.route('/statistics', methods=['GET'])
def get_berth_statistics():
    total = Berth.query.count()
    available = Berth.query.filter_by(status='available').count()
    occupied = Berth.query.filter_by(status='occupied').count()
    maintenance = Berth.query.filter_by(status='maintenance').count()
    
    active_assignments = BerthAssignment.query.filter_by(status='active').count()
    scheduled_assignments = BerthAssignment.query.filter_by(status='scheduled').count()
    completed_assignments = BerthAssignment.query.filter_by(status='completed').count()
    
    return jsonify({
        'total_berths': total,
        'available': available,
        'occupied': occupied,
        'maintenance': maintenance,
        'active_assignments': active_assignments,
        'scheduled_assignments': scheduled_assignments,
        'completed_assignments': completed_assignments,
        'utilization_rate': round((occupied / total * 100), 2) if total > 0 else 0
    })
