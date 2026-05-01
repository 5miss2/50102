from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from models import Appointment, Checkin, SMSRecord
from datetime import datetime, date

checkin = Blueprint('checkin', __name__)

@checkin.route('/')
@login_required
def index():
    if not current_user.is_nurse():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    today = date.today()
    pending_appointments = Appointment.query.filter(
        Appointment.status == 'pending'
    ).join(Appointment.schedule).filter(
        Appointment.schedule.has(date=today)
    ).order_by(Appointment.created_at).all()
    
    checked_in = Checkin.query.join(Appointment).filter(
        Appointment.schedule.has(date=today)
    ).order_by(Checkin.queue_number).all()
    
    return render_template('checkin/index.html', 
                         pending=pending_appointments,
                         checked_in=checked_in)

@checkin.route('/search', methods=['POST'])
@login_required
def search():
    if not current_user.is_nurse():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    search_type = request.form.get('search_type')
    search_value = request.form.get('search_value')
    
    appt = None
    
    if search_type == 'appointment_no':
        appt = Appointment.query.filter_by(
            appointment_no=search_value
        ).first()
    elif search_type == 'phone':
        appt = Appointment.query.filter_by(
            patient_phone=search_value
        ).order_by(Appointment.created_at.desc()).first()
    elif search_type == 'id_card':
        appt = Appointment.query.filter_by(
            patient_id_card=search_value
        ).order_by(Appointment.created_at.desc()).first()
    
    if appt and appt.status == 'pending':
        return render_template('checkin/search_result.html', appointment=appt)
    else:
        flash('未找到有效的预约记录', 'warning')
        return redirect(url_for('checkin.index'))

@checkin.route('/do/<int:appointment_id>', methods=['POST'])
@login_required
def do_checkin(appointment_id):
    if not current_user.is_nurse():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    appt = Appointment.query.get_or_404(appointment_id)
    
    if appt.status != 'pending':
        flash('该预约状态不可报到', 'danger')
        return redirect(url_for('checkin.index'))
    
    today = date.today()
    today_count = Checkin.query.join(Appointment).filter(
        Appointment.schedule.has(date=today)
    ).count()
    
    queue_number = today_count + 1
    
    checkin_record = Checkin(
        appointment_id=appointment_id,
        staff_id=current_user.id,
        queue_number=queue_number
    )
    
    appt.status = 'checked_in'
    appt.checkin_time = datetime.utcnow()
    appt.checkin_staff_id = current_user.id
    
    db.session.add(checkin_record)
    db.session.commit()
    
    sms_content = f'{appt.patient_name}您好，您已成功报到，排队号：{queue_number}。请在候诊区等待叫号。'
    sms = SMSRecord(
        appointment_id=appt.id,
        phone=appt.patient_phone,
        content=sms_content,
        sms_type='checkin_confirm',
        status='sent',
        sent_at=datetime.utcnow()
    )
    db.session.add(sms)
    db.session.commit()
    
    flash(f'报到成功！排队号：{queue_number}', 'success')
    return redirect(url_for('checkin.index'))

@checkin.route('/queue')
@login_required
def queue():
    if not current_user.is_nurse():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    today = date.today()
    queue_list = Checkin.query.join(Appointment).filter(
        Appointment.status == 'checked_in',
        Appointment.schedule.has(date=today)
    ).order_by(Checkin.queue_number).all()
    
    return render_template('checkin/queue.html', queue=queue_list)
