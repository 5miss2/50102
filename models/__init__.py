from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    id_card = db.Column(db.String(18), unique=True)
    role = db.Column(db.String(20), nullable=False, default='patient')
    
    gender = db.Column(db.String(10))
    age = db.Column(db.Integer)
    address = db.Column(db.String(200))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    appointments = db.relationship('Appointment', foreign_keys='Appointment.user_id', backref='patient', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_nurse(self):
        return self.role in ['admin', 'nurse']
    
    def is_doctor(self):
        return self.role in ['admin', 'doctor']
    
    def __repr__(self):
        return f'<User {self.username}>'

class Package(db.Model):
    __tablename__ = 'packages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    original_price = db.Column(db.Float)
    category = db.Column(db.String(50), nullable=False)
    
    suitable_gender = db.Column(db.String(20), default='all')
    min_age = db.Column(db.Integer, default=0)
    max_age = db.Column(db.Integer, default=150)
    
    items = db.Column(db.Text)
    notes = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    schedules = db.relationship('Schedule', backref='package', lazy='dynamic')
    
    def __repr__(self):
        return f'<Package {self.name}>'

class Schedule(db.Model):
    __tablename__ = 'schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    package_id = db.Column(db.Integer, db.ForeignKey('packages.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time_slot = db.Column(db.String(50), nullable=False)
    
    total_slots = db.Column(db.Integer, nullable=False, default=10)
    booked_slots = db.Column(db.Integer, nullable=False, default=0)
    
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    appointments = db.relationship('Appointment', backref='schedule', lazy='dynamic')
    
    def available_slots(self):
        return self.total_slots - self.booked_slots
    
    def is_available(self):
        return self.is_active and self.available_slots() > 0
    
    def __repr__(self):
        return f'<Schedule {self.date} {self.time_slot}>'

class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    appointment_no = db.Column(db.String(20), unique=True, nullable=False)
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedules.id'), nullable=False)
    
    patient_name = db.Column(db.String(50), nullable=False)
    patient_phone = db.Column(db.String(20), nullable=False)
    patient_gender = db.Column(db.String(10))
    patient_age = db.Column(db.Integer)
    patient_id_card = db.Column(db.String(18))
    
    status = db.Column(db.String(20), nullable=False, default='pending')
    
    checkin_time = db.Column(db.DateTime)
    checkin_staff_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    triage_status = db.Column(db.String(20), default='pending')
    triage_time = db.Column(db.DateTime)
    triage_staff_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    triage_notes = db.Column(db.Text)
    
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    report = db.relationship('Report', backref='appointment', uselist=False)
    sms_records = db.relationship('SMSRecord', backref='appointment', lazy='dynamic')
    
    def __repr__(self):
        return f'<Appointment {self.appointment_no}>'

class Checkin(db.Model):
    __tablename__ = 'checkins'
    
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    queue_number = db.Column(db.Integer, nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Checkin {self.queue_number}>'

class Triage(db.Model):
    __tablename__ = 'triages'
    
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    nurse_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    height = db.Column(db.Float)
    weight = db.Column(db.Float)
    blood_pressure = db.Column(db.String(50))
    heart_rate = db.Column(db.Integer)
    temperature = db.Column(db.Float)
    
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Triage {self.id}>'

class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    
    report_no = db.Column(db.String(20), unique=True, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')
    
    summary = db.Column(db.Text)
    conclusion = db.Column(db.Text)
    suggestions = db.Column(db.Text)
    
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    doctor_name = db.Column(db.String(50))
    
    pdf_path = db.Column(db.String(255))
    
    is_read = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('ReportItem', backref='report', lazy='dynamic')
    
    def __repr__(self):
        return f'<Report {self.report_no}>'

class ReportItem(db.Model):
    __tablename__ = 'report_items'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id'), nullable=False)
    
    item_name = db.Column(db.String(100), nullable=False)
    item_code = db.Column(db.String(50))
    
    result = db.Column(db.String(100))
    unit = db.Column(db.String(20))
    reference_range = db.Column(db.String(100))
    
    is_abnormal = db.Column(db.Boolean, default=False)
    
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ReportItem {self.item_name}>'

class SMSRecord(db.Model):
    __tablename__ = 'sms_records'
    
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    
    phone = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    sms_type = db.Column(db.String(50), nullable=False)
    
    status = db.Column(db.String(20), nullable=False, default='pending')
    error_message = db.Column(db.Text)
    
    sent_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SMSRecord {self.phone}>'
