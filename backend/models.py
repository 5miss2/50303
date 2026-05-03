from datetime import datetime
from extensions import db

class Vessel(db.Model):
    __tablename__ = 'vessels'
    
    id = db.Column(db.Integer, primary_key=True)
    vessel_number = db.Column(db.String(20), unique=True, nullable=False)
    vessel_name = db.Column(db.String(100), nullable=False)
    owner_name = db.Column(db.String(50), nullable=False)
    owner_id_card = db.Column(db.String(18))
    contact_phone = db.Column(db.String(20))
    vessel_type = db.Column(db.String(50))
    length = db.Column(db.Float)
    width = db.Column(db.Float)
    tonnage = db.Column(db.Float)
    horsepower = db.Column(db.Float)
    registration_date = db.Column(db.Date, default=datetime.utcnow)
    expiration_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')
    qr_code = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    reports = db.relationship('PortReport', backref='vessel', lazy='dynamic')
    crews = db.relationship('Crew', backref='vessel', lazy='dynamic')
    catches = db.relationship('CatchRegistration', backref='vessel', lazy='dynamic')

class PortReport(db.Model):
    __tablename__ = 'port_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_number = db.Column(db.String(30), unique=True, nullable=False)
    vessel_id = db.Column(db.Integer, db.ForeignKey('vessels.id'), nullable=False)
    report_type = db.Column(db.String(20), nullable=False)
    report_time = db.Column(db.DateTime, default=datetime.utcnow)
    expected_time = db.Column(db.DateTime)
    actual_time = db.Column(db.DateTime)
    port_name = db.Column(db.String(100))
    destination_port = db.Column(db.String(100))
    purpose = db.Column(db.String(255))
    crew_count = db.Column(db.Integer)
    cargo_description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    verified_by = db.Column(db.String(50))
    verified_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Crew(db.Model):
    __tablename__ = 'crews'
    
    id = db.Column(db.Integer, primary_key=True)
    vessel_id = db.Column(db.Integer, db.ForeignKey('vessels.id'))
    name = db.Column(db.String(50), nullable=False)
    id_card = db.Column(db.String(18), unique=True)
    crew_number = db.Column(db.String(20), unique=True)
    position = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    certificate_number = db.Column(db.String(50))
    certificate_validity = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')
    is_verified = db.Column(db.Boolean, default=False)
    verified_at = db.Column(db.DateTime)
    verified_by = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CatchRegistration(db.Model):
    __tablename__ = 'catch_registrations'
    
    id = db.Column(db.Integer, primary_key=True)
    registration_number = db.Column(db.String(30), unique=True, nullable=False)
    vessel_id = db.Column(db.Integer, db.ForeignKey('vessels.id'))
    report_id = db.Column(db.Integer, db.ForeignKey('port_reports.id'))
    qr_code = db.Column(db.String(255))
    scan_time = db.Column(db.DateTime, default=datetime.utcnow)
    fishing_area = db.Column(db.String(100))
    fishing_date = db.Column(db.Date)
    species = db.Column(db.String(100))
    weight = db.Column(db.Float)
    unit = db.Column(db.String(10), default='kg')
    quality = db.Column(db.String(20))
    destination = db.Column(db.String(100))
    handler = db.Column(db.String(50))
    status = db.Column(db.String(20), default='registered')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Alert(db.Model):
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    alert_number = db.Column(db.String(30), unique=True, nullable=False)
    alert_type = db.Column(db.String(50), nullable=False)
    vessel_id = db.Column(db.Integer, db.ForeignKey('vessels.id'))
    vessel_name = db.Column(db.String(100))
    report_id = db.Column(db.Integer, db.ForeignKey('port_reports.id'))
    alert_time = db.Column(db.DateTime, default=datetime.utcnow)
    description = db.Column(db.Text)
    severity = db.Column(db.String(20), default='medium')
    status = db.Column(db.String(20), default='active')
    handled_by = db.Column(db.String(50))
    handled_at = db.Column(db.DateTime)
    handling_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Berth(db.Model):
    __tablename__ = 'berths'
    
    id = db.Column(db.Integer, primary_key=True)
    berth_number = db.Column(db.String(20), unique=True, nullable=False)
    berth_name = db.Column(db.String(100))
    location = db.Column(db.String(255))
    length = db.Column(db.Float)
    width = db.Column(db.Float)
    max_tonnage = db.Column(db.Float)
    status = db.Column(db.String(20), default='available')
    current_vessel_id = db.Column(db.Integer, db.ForeignKey('vessels.id'))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class BerthAssignment(db.Model):
    __tablename__ = 'berth_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    assignment_number = db.Column(db.String(30), unique=True, nullable=False)
    berth_id = db.Column(db.Integer, db.ForeignKey('berths.id'), nullable=False)
    vessel_id = db.Column(db.Integer, db.ForeignKey('vessels.id'), nullable=False)
    report_id = db.Column(db.Integer, db.ForeignKey('port_reports.id'))
    assigned_by = db.Column(db.String(50))
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    expected_start = db.Column(db.DateTime)
    expected_end = db.Column(db.DateTime)
    actual_start = db.Column(db.DateTime)
    actual_end = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='scheduled')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50))
    role = db.Column(db.String(20), default='operator')
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    status = db.Column(db.String(20), default='active')
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
