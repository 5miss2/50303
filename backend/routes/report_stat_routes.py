from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from extensions import db
from models import Vessel, PortReport, Crew, CatchRegistration, Alert, BerthAssignment

report_stat_bp = Blueprint('statistics', __name__)

@report_stat_bp.route('/dashboard', methods=['GET'])
def get_dashboard_stats():
    today = datetime.utcnow().date()
    
    total_vessels = Vessel.query.count()
    active_vessels = Vessel.query.filter_by(status='active').count()
    
    reports_today = PortReport.query.filter(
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
    
    pending_reports = PortReport.query.filter_by(status='pending').count()
    
    total_crew = Crew.query.count()
    verified_crew = Crew.query.filter_by(is_verified=True).count()
    
    active_alerts = Alert.query.filter_by(status='active').count()
    high_alerts = Alert.query.filter_by(status='active', severity='high').count()
    
    catch_today = CatchRegistration.query.filter(
        db.func.date(CatchRegistration.scan_time) == today
    ).count()
    
    catch_weight_today = db.session.query(
        db.func.sum(CatchRegistration.weight)
    ).filter(
        db.func.date(CatchRegistration.scan_time) == today
    ).scalar() or 0
    
    return jsonify({
        'vessels': {
            'total': total_vessels,
            'active': active_vessels
        },
        'reports': {
            'today_total': reports_today,
            'today_incoming': incoming_today,
            'today_outgoing': outgoing_today,
            'pending': pending_reports
        },
        'crew': {
            'total': total_crew,
            'verified': verified_crew
        },
        'alerts': {
            'active': active_alerts,
            'high_severity': high_alerts
        },
        'catch': {
            'today_total': catch_today,
            'today_weight': float(catch_weight_today)
        }
    })

@report_stat_bp.route('/vessels-trend', methods=['GET'])
def get_vessels_trend():
    days = request.args.get('days', 30, type=int)
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    results = db.session.query(
        db.func.date(Vessel.created_at).label('date'),
        db.func.count(Vessel.id).label('count')
    ).filter(
        Vessel.created_at >= start_date
    ).group_by(
        db.func.date(Vessel.created_at)
    ).order_by(
        db.func.date(Vessel.created_at)
    ).all()
    
    trend_data = [
        {'date': r[0].isoformat(), 'count': r[1]}
        for r in results
    ]
    
    return jsonify({
        'period_days': days,
        'trend': trend_data
    })

@report_stat_bp.route('/reports-trend', methods=['GET'])
def get_reports_trend():
    days = request.args.get('days', 30, type=int)
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    results = db.session.query(
        db.func.date(PortReport.created_at).label('date'),
        PortReport.report_type,
        db.func.count(PortReport.id).label('count')
    ).filter(
        PortReport.created_at >= start_date
    ).group_by(
        db.func.date(PortReport.created_at),
        PortReport.report_type
    ).order_by(
        db.func.date(PortReport.created_at)
    ).all()
    
    trend_data = {}
    for r in results:
        date_str = r[0].isoformat()
        report_type = r[1]
        count = r[2]
        
        if date_str not in trend_data:
            trend_data[date_str] = {'date': date_str, 'incoming': 0, 'outgoing': 0, 'total': 0}
        
        if report_type == 'incoming':
            trend_data[date_str]['incoming'] = count
        elif report_type == 'outgoing':
            trend_data[date_str]['outgoing'] = count
        
        trend_data[date_str]['total'] += count
    
    return jsonify({
        'period_days': days,
        'trend': list(trend_data.values())
    })

@report_stat_bp.route('/catch-statistics', methods=['GET'])
def get_catch_statistics():
    days = request.args.get('days', 30, type=int)
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    species_stats = db.session.query(
        CatchRegistration.species,
        db.func.count(CatchRegistration.id).label('count'),
        db.func.sum(CatchRegistration.weight).label('total_weight')
    ).filter(
        CatchRegistration.scan_time >= start_date,
        CatchRegistration.species.isnot(None)
    ).group_by(
        CatchRegistration.species
    ).all()
    
    species_distribution = [
        {
            'species': s[0],
            'count': s[1],
            'total_weight': float(s[2]) if s[2] else 0
        }
        for s in species_stats
    ]
    
    daily_stats = db.session.query(
        db.func.date(CatchRegistration.scan_time).label('date'),
        db.func.count(CatchRegistration.id).label('count'),
        db.func.sum(CatchRegistration.weight).label('total_weight')
    ).filter(
        CatchRegistration.scan_time >= start_date
    ).group_by(
        db.func.date(CatchRegistration.scan_time)
    ).order_by(
        db.func.date(CatchRegistration.scan_time)
    ).all()
    
    daily_trend = [
        {
            'date': d[0].isoformat(),
            'count': d[1],
            'total_weight': float(d[2]) if d[2] else 0
        }
        for d in daily_stats
    ]
    
    return jsonify({
        'period_days': days,
        'species_distribution': species_distribution,
        'daily_trend': daily_trend
    })

@report_stat_bp.route('/alert-statistics', methods=['GET'])
def get_alert_statistics():
    days = request.args.get('days', 30, type=int)
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    type_stats = db.session.query(
        Alert.alert_type,
        db.func.count(Alert.id).label('count')
    ).filter(
        Alert.alert_time >= start_date,
        Alert.alert_type.isnot(None)
    ).group_by(
        Alert.alert_type
    ).all()
    
    type_distribution = [
        {'type': t[0], 'count': t[1]}
        for t in type_stats
    ]
    
    status_stats = db.session.query(
        Alert.status,
        db.func.count(Alert.id).label('count')
    ).filter(
        Alert.alert_time >= start_date
    ).group_by(
        Alert.status
    ).all()
    
    status_distribution = [
        {'status': s[0], 'count': s[1]}
        for s in status_stats
    ]
    
    severity_stats = db.session.query(
        Alert.severity,
        db.func.count(Alert.id).label('count')
    ).filter(
        Alert.alert_time >= start_date
    ).group_by(
        Alert.severity
    ).all()
    
    severity_distribution = [
        {'severity': s[0], 'count': s[1]}
        for s in severity_stats
    ]
    
    return jsonify({
        'period_days': days,
        'type_distribution': type_distribution,
        'status_distribution': status_distribution,
        'severity_distribution': severity_distribution
    })

@report_stat_bp.route('/berth-utilization', methods=['GET'])
def get_berth_utilization():
    days = request.args.get('days', 30, type=int)
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    daily_stats = db.session.query(
        db.func.date(BerthAssignment.assigned_at).label('date'),
        db.func.count(BerthAssignment.id).label('count')
    ).filter(
        BerthAssignment.assigned_at >= start_date
    ).group_by(
        db.func.date(BerthAssignment.assigned_at)
    ).order_by(
        db.func.date(BerthAssignment.assigned_at)
    ).all()
    
    daily_trend = [
        {'date': d[0].isoformat(), 'count': d[1]}
        for d in daily_stats
    ]
    
    status_stats = db.session.query(
        BerthAssignment.status,
        db.func.count(BerthAssignment.id).label('count')
    ).filter(
        BerthAssignment.assigned_at >= start_date
    ).group_by(
        BerthAssignment.status
    ).all()
    
    status_distribution = [
        {'status': s[0], 'count': s[1]}
        for s in status_stats
    ]
    
    return jsonify({
        'period_days': days,
        'daily_trend': daily_trend,
        'status_distribution': status_distribution
    })

@report_stat_bp.route('/monthly-report', methods=['GET'])
def get_monthly_report():
    year = request.args.get('year', datetime.utcnow().year, type=int)
    month = request.args.get('month', datetime.utcnow().month, type=int)
    
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
    vessel_count = Vessel.query.filter(
        Vessel.created_at >= start_date,
        Vessel.created_at < end_date
    ).count()
    
    report_count = PortReport.query.filter(
        PortReport.created_at >= start_date,
        PortReport.created_at < end_date
    ).count()
    
    incoming_count = PortReport.query.filter(
        PortReport.created_at >= start_date,
        PortReport.created_at < end_date,
        PortReport.report_type == 'incoming'
    ).count()
    
    outgoing_count = PortReport.query.filter(
        PortReport.created_at >= start_date,
        PortReport.created_at < end_date,
        PortReport.report_type == 'outgoing'
    ).count()
    
    catch_count = CatchRegistration.query.filter(
        CatchRegistration.scan_time >= start_date,
        CatchRegistration.scan_time < end_date
    ).count()
    
    catch_weight = db.session.query(
        db.func.sum(CatchRegistration.weight)
    ).filter(
        CatchRegistration.scan_time >= start_date,
        CatchRegistration.scan_time < end_date
    ).scalar() or 0
    
    alert_count = Alert.query.filter(
        Alert.alert_time >= start_date,
        Alert.alert_time < end_date
    ).count()
    
    return jsonify({
        'year': year,
        'month': month,
        'vessel_registrations': vessel_count,
        'port_reports': {
            'total': report_count,
            'incoming': incoming_count,
            'outgoing': outgoing_count
        },
        'catch_registrations': {
            'count': catch_count,
            'total_weight': float(catch_weight)
        },
        'alerts': alert_count
    })
