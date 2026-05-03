from flask import Blueprint, request, jsonify
from datetime import datetime, date
import uuid
from extensions import db
from config import Config
from models import Alert, Vessel, PortReport

alert_bp = Blueprint('alerts', __name__)

def generate_alert_number():
    return f"AL{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"

def is_fishing_season():
    today = date.today()
    season_start = date(today.year, Config.FISHING_SEASON_START[0], Config.FISHING_SEASON_START[1])
    season_end = date(today.year, Config.FISHING_SEASON_END[0], Config.FISHING_SEASON_END[1])
    return season_start <= today <= season_end

@alert_bp.route('/', methods=['GET'])
def get_alerts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    alert_type = request.args.get('alert_type')
    status = request.args.get('status')
    severity = request.args.get('severity')
    
    query = Alert.query
    
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    if status:
        query = query.filter(Alert.status == status)
    if severity:
        query = query.filter(Alert.severity == severity)
    
    pagination = query.order_by(Alert.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    alerts = []
    for a in pagination.items:
        vessel = Vessel.query.get(a.vessel_id) if a.vessel_id else None
        alerts.append({
            'id': a.id,
            'alert_number': a.alert_number,
            'alert_type': a.alert_type,
            'vessel_id': a.vessel_id,
            'vessel_name': a.vessel_name or (vessel.vessel_name if vessel else None),
            'report_id': a.report_id,
            'alert_time': a.alert_time.isoformat() if a.alert_time else None,
            'description': a.description,
            'severity': a.severity,
            'status': a.status,
            'handled_by': a.handled_by,
            'handled_at': a.handled_at.isoformat() if a.handled_at else None,
            'handling_notes': a.handling_notes,
            'created_at': a.created_at.isoformat() if a.created_at else None
        })
    
    return jsonify({
        'alerts': alerts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@alert_bp.route('/<int:alert_id>', methods=['GET'])
def get_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    vessel = Vessel.query.get(alert.vessel_id) if alert.vessel_id else None
    
    return jsonify({
        'id': alert.id,
        'alert_number': alert.alert_number,
        'alert_type': alert.alert_type,
        'vessel_id': alert.vessel_id,
        'vessel_name': alert.vessel_name or (vessel.vessel_name if vessel else None),
        'report_id': alert.report_id,
        'alert_time': alert.alert_time.isoformat() if alert.alert_time else None,
        'description': alert.description,
        'severity': alert.severity,
        'status': alert.status,
        'handled_by': alert.handled_by,
        'handled_at': alert.handled_at.isoformat() if alert.handled_at else None,
        'handling_notes': alert.handling_notes,
        'created_at': alert.created_at.isoformat() if alert.created_at else None
    })

@alert_bp.route('/check-fishing-season', methods=['POST'])
def check_fishing_season_violation():
    data = request.get_json()
    report_id = data.get('report_id')
    
    if not is_fishing_season():
        return jsonify({
            'is_violation': False,
            'message': '当前不在休渔期'
        })
    
    report = PortReport.query.get(report_id)
    if not report:
        return jsonify({'message': '报备记录不存在'}), 404
    
    if report.report_type == 'outgoing':
        vessel = Vessel.query.get(report.vessel_id)
        
        alert = Alert(
            alert_number=generate_alert_number(),
            alert_type='fishing_season_violation',
            vessel_id=report.vessel_id,
            vessel_name=vessel.vessel_name if vessel else None,
            report_id=report.id,
            alert_time=datetime.utcnow(),
            description=f'休渔期违规预警：渔船 {vessel.vessel_name if vessel else "未知"} 于休渔期申请出港报备',
            severity='high',
            status='active'
        )
        
        db.session.add(alert)
        db.session.commit()
        
        return jsonify({
            'is_violation': True,
            'alert_id': alert.id,
            'alert_number': alert.alert_number,
            'message': '检测到休渔期违规出港，已生成预警'
        })
    
    return jsonify({
        'is_violation': False,
        'message': '无违规行为'
    })

@alert_bp.route('/create', methods=['POST'])
def create_alert():
    data = request.get_json()
    
    alert = Alert(
        alert_number=generate_alert_number(),
        alert_type=data.get('alert_type'),
        vessel_id=data.get('vessel_id'),
        vessel_name=data.get('vessel_name'),
        report_id=data.get('report_id'),
        alert_time=datetime.utcnow(),
        description=data.get('description'),
        severity=data.get('severity', 'medium'),
        status='active'
    )
    
    db.session.add(alert)
    db.session.commit()
    
    return jsonify({
        'message': '预警创建成功',
        'alert_id': alert.id,
        'alert_number': alert.alert_number
    }), 201

@alert_bp.route('/<int:alert_id>/handle', methods=['POST'])
def handle_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    data = request.get_json()
    
    alert.status = 'handled'
    alert.handled_by = data.get('handled_by', '系统管理员')
    alert.handled_at = datetime.utcnow()
    alert.handling_notes = data.get('handling_notes')
    
    db.session.commit()
    
    return jsonify({
        'message': '预警已处理',
        'alert_id': alert.id
    })

@alert_bp.route('/<int:alert_id>/ignore', methods=['POST'])
def ignore_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    data = request.get_json()
    
    alert.status = 'ignored'
    alert.handled_by = data.get('handled_by', '系统管理员')
    alert.handled_at = datetime.utcnow()
    alert.handling_notes = data.get('handling_notes', '忽略此预警')
    
    db.session.commit()
    
    return jsonify({
        'message': '预警已忽略',
        'alert_id': alert.id
    })

@alert_bp.route('/statistics', methods=['GET'])
def get_alert_statistics():
    today = datetime.utcnow().date()
    
    total_today = Alert.query.filter(
        db.func.date(Alert.alert_time) == today
    ).count()
    
    active = Alert.query.filter_by(status='active').count()
    handled = Alert.query.filter_by(status='handled').count()
    ignored = Alert.query.filter_by(status='ignored').count()
    
    high_severity = Alert.query.filter_by(severity='high', status='active').count()
    medium_severity = Alert.query.filter_by(severity='medium', status='active').count()
    low_severity = Alert.query.filter_by(severity='low', status='active').count()
    
    type_stats = db.session.query(
        Alert.alert_type,
        db.func.count(Alert.id).label('count')
    ).filter(
        Alert.alert_type.isnot(None)
    ).group_by(Alert.alert_type).all()
    
    type_distribution = [{'type': t[0], 'count': t[1]} for t in type_stats]
    
    return jsonify({
        'today_total': total_today,
        'active': active,
        'handled': handled,
        'ignored': ignored,
        'high_severity': high_severity,
        'medium_severity': medium_severity,
        'low_severity': low_severity,
        'type_distribution': type_distribution,
        'is_fishing_season': is_fishing_season()
    })

@alert_bp.route('/fishing-season-info', methods=['GET'])
def get_fishing_season_info():
    today = date.today()
    season_start = date(today.year, Config.FISHING_SEASON_START[0], Config.FISHING_SEASON_START[1])
    season_end = date(today.year, Config.FISHING_SEASON_END[0], Config.FISHING_SEASON_END[1])
    
    days_until_start = (season_start - today).days if today < season_start else 0
    days_until_end = (season_end - today).days if today < season_end else 0
    
    return jsonify({
        'fishing_season_start': season_start.isoformat(),
        'fishing_season_end': season_end.isoformat(),
        'is_currently_fishing_season': is_fishing_season(),
        'days_until_start': days_until_start,
        'days_until_end': days_until_end
    })
