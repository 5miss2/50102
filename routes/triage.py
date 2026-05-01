from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from models import Appointment, Triage, SMSRecord
from datetime import datetime, date

triage = Blueprint('triage', __name__)

@triage.route('/')
@login_required
def index():
    if not current_user.is_nurse():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    today = date.today()
    pending_list = Appointment.query.filter(
        Appointment.status == 'checked_in',
        Appointment.triage_status == 'pending'
    ).join(Appointment.schedule).filter(
        Appointment.schedule.has(date=today)
    ).order_by(Appointment.checkin_time).all()
    
    triaged_list = Appointment.query.filter(
        Appointment.triage_status == 'completed'
    ).join(Appointment.schedule).filter(
        Appointment.schedule.has(date=today)
    ).order_by(Appointment.triage_time.desc()).all()
    
    return render_template('triage/index.html', 
                         pending=pending_list,
                         triaged=triaged_list)

@triage.route('/record/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def record(appointment_id):
    if not current_user.is_nurse():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    appt = Appointment.query.get_or_404(appointment_id)
    
    if appt.status != 'checked_in':
        flash('该预约状态不可进行分检', 'danger')
        return redirect(url_for('triage.index'))
    
    existing_triage = Triage.query.filter_by(appointment_id=appointment_id).first()
    
    if request.method == 'POST':
        if existing_triage:
            existing_triage.height = request.form.get('height', type=float)
            existing_triage.weight = request.form.get('weight', type=float)
            existing_triage.blood_pressure = request.form.get('blood_pressure')
            existing_triage.heart_rate = request.form.get('heart_rate', type=int)
            existing_triage.temperature = request.form.get('temperature', type=float)
            existing_triage.notes = request.form.get('notes')
        else:
            new_triage = Triage(
                appointment_id=appointment_id,
                nurse_id=current_user.id,
                height=request.form.get('height', type=float),
                weight=request.form.get('weight', type=float),
                blood_pressure=request.form.get('blood_pressure'),
                heart_rate=request.form.get('heart_rate', type=int),
                temperature=request.form.get('temperature', type=float),
                notes=request.form.get('notes')
            )
            db.session.add(new_triage)
        
        appt.triage_status = 'completed'
        appt.triage_time = datetime.utcnow()
        appt.triage_staff_id = current_user.id
        appt.triage_notes = request.form.get('notes')
        
        db.session.commit()
        
        sms_content = f'{appt.patient_name}您好，您的体检分检已完成，现在可以前往各科室进行检查。'
        sms = SMSRecord(
            appointment_id=appt.id,
            phone=appt.patient_phone,
            content=sms_content,
            sms_type='triage_complete',
            status='sent',
            sent_at=datetime.utcnow()
        )
        db.session.add(sms)
        db.session.commit()
        
        flash('分检记录已保存', 'success')
        return redirect(url_for('triage.index'))
    
    return render_template('triage/form.html', 
                         appointment=appt,
                         triage=existing_triage)

@triage.route('/view/<int:appointment_id>')
@login_required
def view(appointment_id):
    if not current_user.is_nurse():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    appt = Appointment.query.get_or_404(appointment_id)
    triage_record = Triage.query.filter_by(appointment_id=appointment_id).first()
    
    return render_template('triage/view.html', 
                         appointment=appt,
                         triage=triage_record)
