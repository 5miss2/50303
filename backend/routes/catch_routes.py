from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid
from extensions import db
from models import CatchRegistration, Vessel, PortReport

catch_bp = Blueprint('catch', __name__)

def generate_registration_number():
    return f"CT{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"

def generate_qr_code(data):
    return f"QRCT{data.get('registration_number', '')}"

@catch_bp.route('/', methods=['GET'])
def get_catches():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    vessel_id = request.args.get('vessel_id', type=int)
    status = request.args.get('status')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = CatchRegistration.query
    
    if vessel_id:
        query = query.filter(CatchRegistration.vessel_id == vessel_id)
    if status:
        query = query.filter(CatchRegistration.status == status)
    if start_date:
        query = query.filter(db.func.date(CatchRegistration.scan_time) >= datetime.fromisoformat(start_date).date())
    if end_date:
        query = query.filter(db.func.date(CatchRegistration.scan_time) <= datetime.fromisoformat(end_date).date())
    
    pagination = query.order_by(CatchRegistration.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    catches = []
    for c in pagination.items:
        vessel = Vessel.query.get(c.vessel_id) if c.vessel_id else None
        report = PortReport.query.get(c.report_id) if c.report_id else None
        catches.append({
            'id': c.id,
            'registration_number': c.registration_number,
            'vessel_id': c.vessel_id,
            'vessel_name': vessel.vessel_name if vessel else None,
            'vessel_number': vessel.vessel_number if vessel else None,
            'report_id': c.report_id,
            'report_number': report.report_number if report else None,
            'qr_code': c.qr_code,
            'scan_time': c.scan_time.isoformat() if c.scan_time else None,
            'fishing_area': c.fishing_area,
            'fishing_date': c.fishing_date.isoformat() if c.fishing_date else None,
            'species': c.species,
            'weight': c.weight,
            'unit': c.unit,
            'quality': c.quality,
            'destination': c.destination,
            'handler': c.handler,
            'status': c.status,
            'notes': c.notes,
            'created_at': c.created_at.isoformat() if c.created_at else None
        })
    
    return jsonify({
        'catches': catches,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@catch_bp.route('/<int:catch_id>', methods=['GET'])
def get_catch(catch_id):
    catch = CatchRegistration.query.get_or_404(catch_id)
    vessel = Vessel.query.get(catch.vessel_id) if catch.vessel_id else None
    report = PortReport.query.get(catch.report_id) if catch.report_id else None
    
    return jsonify({
        'id': catch.id,
        'registration_number': catch.registration_number,
        'vessel_id': catch.vessel_id,
        'vessel_name': vessel.vessel_name if vessel else None,
        'vessel_number': vessel.vessel_number if vessel else None,
        'report_id': catch.report_id,
        'report_number': report.report_number if report else None,
        'qr_code': catch.qr_code,
        'scan_time': catch.scan_time.isoformat() if catch.scan_time else None,
        'fishing_area': catch.fishing_area,
        'fishing_date': catch.fishing_date.isoformat() if catch.fishing_date else None,
        'species': catch.species,
        'weight': catch.weight,
        'unit': catch.unit,
        'quality': catch.quality,
        'destination': catch.destination,
        'handler': catch.handler,
        'status': catch.status,
        'notes': catch.notes,
        'created_at': catch.created_at.isoformat() if catch.created_at else None
    })

@catch_bp.route('/scan', methods=['POST'])
def scan_catch():
    data = request.get_json()
    
    registration_number = generate_registration_number()
    qr_code = generate_qr_code({'registration_number': registration_number})
    
    catch = CatchRegistration(
        registration_number=registration_number,
        vessel_id=data.get('vessel_id'),
        report_id=data.get('report_id'),
        qr_code=qr_code,
        scan_time=datetime.utcnow(),
        fishing_area=data.get('fishing_area'),
        species=data.get('species'),
        weight=data.get('weight'),
        unit=data.get('unit', 'kg'),
        quality=data.get('quality'),
        destination=data.get('destination'),
        handler=data.get('handler'),
        status='registered',
        notes=data.get('notes')
    )
    
    if data.get('fishing_date'):
        catch.fishing_date = datetime.fromisoformat(data['fishing_date']).date()
    
    db.session.add(catch)
    db.session.commit()
    
    return jsonify({
        'message': '渔获物扫码登记成功',
        'catch_id': catch.id,
        'registration_number': catch.registration_number,
        'qr_code': catch.qr_code
    }), 201

@catch_bp.route('/<int:catch_id>', methods=['PUT'])
def update_catch(catch_id):
    catch = CatchRegistration.query.get_or_404(catch_id)
    data = request.get_json()
    
    catch.fishing_area = data.get('fishing_area', catch.fishing_area)
    catch.species = data.get('species', catch.species)
    catch.weight = data.get('weight', catch.weight)
    catch.unit = data.get('unit', catch.unit)
    catch.quality = data.get('quality', catch.quality)
    catch.destination = data.get('destination', catch.destination)
    catch.handler = data.get('handler', catch.handler)
    catch.notes = data.get('notes', catch.notes)
    
    if data.get('fishing_date'):
        catch.fishing_date = datetime.fromisoformat(data['fishing_date']).date()
    
    db.session.commit()
    
    return jsonify({'message': '渔获物信息更新成功'})

@catch_bp.route('/<int:catch_id>/confirm', methods=['POST'])
def confirm_catch(catch_id):
    catch = CatchRegistration.query.get_or_404(catch_id)
    data = request.get_json()
    
    catch.status = 'confirmed'
    catch.handler = data.get('handler', catch.handler)
    
    db.session.commit()
    
    return jsonify({'message': '渔获物登记已确认'})

@catch_bp.route('/statistics', methods=['GET'])
def get_catch_statistics():
    today = datetime.utcnow().date()
    
    total_today = CatchRegistration.query.filter(
        db.func.date(CatchRegistration.scan_time) == today
    ).count()
    
    weight_today = db.session.query(
        db.func.sum(CatchRegistration.weight)
    ).filter(
        db.func.date(CatchRegistration.scan_time) == today
    ).scalar() or 0
    
    species_stats = db.session.query(
        CatchRegistration.species,
        db.func.count(CatchRegistration.id).label('count'),
        db.func.sum(CatchRegistration.weight).label('total_weight')
    ).filter(
        CatchRegistration.species.isnot(None)
    ).group_by(CatchRegistration.species).all()
    
    species_distribution = [
        {
            'species': s[0],
            'count': s[1],
            'total_weight': float(s[2]) if s[2] else 0
        }
        for s in species_stats
    ]
    
    return jsonify({
        'today_total': total_today,
        'today_weight': float(weight_today),
        'species_distribution': species_distribution
    })
