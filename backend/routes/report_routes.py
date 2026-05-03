from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid
from extensions import db
from models import PortReport, Vessel

report_bp = Blueprint('reports', __name__)

def generate_report_number():
    return f"RP{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"

@report_bp.route('/', methods=['GET'])
def get_reports():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    report_type = request.args.get('report_type')
    status = request.args.get('status')
    vessel_id = request.args.get('vessel_id', type=int)
    
    query = PortReport.query
    
    if report_type:
        query = query.filter(PortReport.report_type == report_type)
    if status:
        query = query.filter(PortReport.status == status)
    if vessel_id:
        query = query.filter(PortReport.vessel_id == vessel_id)
    
    pagination = query.order_by(PortReport.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    reports = []
    for r in pagination.items:
        vessel = Vessel.query.get(r.vessel_id)
        reports.append({
            'id': r.id,
            'report_number': r.report_number,
            'vessel_id': r.vessel_id,
            'vessel_name': vessel.vessel_name if vessel else None,
            'vessel_number': vessel.vessel_number if vessel else None,
            'report_type': r.report_type,
            'report_time': r.report_time.isoformat() if r.report_time else None,
            'expected_time': r.expected_time.isoformat() if r.expected_time else None,
            'actual_time': r.actual_time.isoformat() if r.actual_time else None,
            'port_name': r.port_name,
            'destination_port': r.destination_port,
            'purpose': r.purpose,
            'crew_count': r.crew_count,
            'cargo_description': r.cargo_description,
            'status': r.status,
            'verified_by': r.verified_by,
            'verified_at': r.verified_at.isoformat() if r.verified_at else None,
            'notes': r.notes,
            'created_at': r.created_at.isoformat() if r.created_at else None
        })
    
    return jsonify({
        'reports': reports,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@report_bp.route('/<int:report_id>', methods=['GET'])
def get_report(report_id):
    report = PortReport.query.get_or_404(report_id)
    vessel = Vessel.query.get(report.vessel_id)
    
    return jsonify({
        'id': report.id,
        'report_number': report.report_number,
        'vessel_id': report.vessel_id,
        'vessel_name': vessel.vessel_name if vessel else None,
        'vessel_number': vessel.vessel_number if vessel else None,
        'report_type': report.report_type,
        'report_time': report.report_time.isoformat() if report.report_time else None,
        'expected_time': report.expected_time.isoformat() if report.expected_time else None,
        'actual_time': report.actual_time.isoformat() if report.actual_time else None,
        'port_name': report.port_name,
        'destination_port': report.destination_port,
        'purpose': report.purpose,
        'crew_count': report.crew_count,
        'cargo_description': report.cargo_description,
        'status': report.status,
        'verified_by': report.verified_by,
        'verified_at': report.verified_at.isoformat() if report.verified_at else None,
        'notes': report.notes,
        'created_at': report.created_at.isoformat() if report.created_at else None
    })

@report_bp.route('/', methods=['POST'])
def create_report():
    data = request.get_json()
    
    vessel = Vessel.query.get(data.get('vessel_id'))
    if not vessel:
        return jsonify({'message': '渔船不存在'}), 404
    
    report = PortReport(
        report_number=generate_report_number(),
        vessel_id=data.get('vessel_id'),
        report_type=data.get('report_type'),
        port_name=data.get('port_name'),
        destination_port=data.get('destination_port'),
        purpose=data.get('purpose'),
        crew_count=data.get('crew_count'),
        cargo_description=data.get('cargo_description'),
        status='pending',
        notes=data.get('notes')
    )
    
    if data.get('expected_time'):
        report.expected_time = datetime.fromisoformat(data['expected_time'])
    
    db.session.add(report)
    db.session.commit()
    
    return jsonify({
        'message': '报备创建成功',
        'report_id': report.id,
        'report_number': report.report_number
    }), 201

@report_bp.route('/<int:report_id>/verify', methods=['POST'])
def verify_report(report_id):
    report = PortReport.query.get_or_404(report_id)
    data = request.get_json()
    
    report.status = 'verified'
    report.verified_by = data.get('verified_by', '系统管理员')
    report.verified_at = datetime.utcnow()
    report.actual_time = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'message': '报备已核实'})

@report_bp.route('/<int:report_id>', methods=['PUT'])
def update_report(report_id):
    report = PortReport.query.get_or_404(report_id)
    data = request.get_json()
    
    report.port_name = data.get('port_name', report.port_name)
    report.destination_port = data.get('destination_port', report.destination_port)
    report.purpose = data.get('purpose', report.purpose)
    report.crew_count = data.get('crew_count', report.crew_count)
    report.cargo_description = data.get('cargo_description', report.cargo_description)
    report.notes = data.get('notes', report.notes)
    
    if data.get('expected_time'):
        report.expected_time = datetime.fromisoformat(data['expected_time'])
    
    db.session.commit()
    
    return jsonify({'message': '报备信息更新成功'})

@report_bp.route('/<int:report_id>/cancel', methods=['POST'])
def cancel_report(report_id):
    report = PortReport.query.get_or_404(report_id)
    
    if report.status == 'verified':
        return jsonify({'message': '已核实的报备无法取消'}), 400
    
    report.status = 'cancelled'
    db.session.commit()
    
    return jsonify({'message': '报备已取消'})

@report_bp.route('/statistics', methods=['GET'])
def get_report_statistics():
    today = datetime.utcnow().date()
    
    total_today = PortReport.query.filter(
        db.func.date(PortReport.created_at) == today
    ).count()
    
    incoming_today = PortReport.query.filter(
        db.func.date(PortReport.created_at) == today,
        PortReport.report_type == 'incoming'
    ).count()
    
    outgoing_today = PortReport.query.filter(
        db.func.date(PortReport.created_at) == today,
        PortReport.report_type == 'outgoing'
    ).count()
    
    pending = PortReport.query.filter_by(status='pending').count()
    verified = PortReport.query.filter_by(status='verified').count()
    
    return jsonify({
        'today_total': total_today,
        'today_incoming': incoming_today,
        'today_outgoing': outgoing_today,
        'pending': pending,
        'verified': verified
    })
