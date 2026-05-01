from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from models import Appointment, Schedule, Package, SMSRecord
from datetime import datetime
import random
import string

appointment = Blueprint('appointment', __name__)

def generate_appointment_no():
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=4))
    return f'TJ{timestamp}{random_str}'

@appointment.route('/')
@login_required
def list():
    if current_user.is_admin():
        appointments = Appointment.query.order_by(Appointment.created_at.desc()).all()
    elif current_user.is_nurse():
        appointments = Appointment.query.order_by(Appointment.created_at.desc()).all()
    else:
        appointments = Appointment.query.filter_by(
            user_id=current_user.id
        ).order_by(Appointment.created_at.desc()).all()
    
    return render_template('appointment/list.html', appointments=appointments)

@appointment.route('/create/<int:schedule_id>', methods=['GET', 'POST'])
@login_required
def create(schedule_id):
    schedule_item = Schedule.query.get_or_404(schedule_id)
    
    if not schedule_item.is_available():
        flash('该时段号源已满', 'danger')
        return redirect(url_for('package.detail', package_id=schedule_item.package_id))
    
    if request.method == 'POST':
        appointment_no = generate_appointment_no()
        
        appt = Appointment(
            appointment_no=appointment_no,
            user_id=current_user.id,
            schedule_id=schedule_id,
            patient_name=request.form.get('patient_name', current_user.real_name),
            patient_phone=request.form.get('patient_phone', current_user.phone),
            patient_gender=request.form.get('patient_gender', current_user.gender),
            patient_age=request.form.get('patient_age', current_user.age, type=int),
            patient_id_card=request.form.get('patient_id_card', current_user.id_card),
            notes=request.form.get('notes'),
            status='pending'
        )
        
        schedule_item.booked_slots += 1
        
        db.session.add(appt)
        db.session.commit()
        
        sms_content = f'您已成功预约{schedule_item.package.name}体检套餐，预约号：{appointment_no}，时间：{schedule_item.date} {schedule_item.time_slot}。请按时前往。'
        sms = SMSRecord(
            appointment_id=appt.id,
            phone=appt.patient_phone,
            content=sms_content,
            sms_type='appointment_confirm',
            status='sent',
            sent_at=datetime.utcnow()
        )
        db.session.add(sms)
        db.session.commit()
        
        flash(f'预约成功！预约号：{appointment_no}', 'success')
        return redirect(url_for('appointment.list'))
    
    return render_template('appointment/form.html', 
                         schedule=schedule_item, 
                         package=schedule_item.package)

@appointment.route('/<int:appointment_id>')
@login_required
def detail(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    
    if not current_user.is_admin() and not current_user.is_nurse():
        if appt.user_id != current_user.id:
            flash('权限不足', 'danger')
            return redirect(url_for('main.index'))
    
    return render_template('appointment/detail.html', appointment=appt)

@appointment.route('/cancel/<int:appointment_id>')
@login_required
def cancel(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    
    if not current_user.is_admin() and appt.user_id != current_user.id:
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    if appt.status not in ['pending']:
        flash('该预约状态不可取消', 'danger')
        return redirect(url_for('appointment.list'))
    
    appt.status = 'cancelled'
    appt.schedule.booked_slots -= 1
    db.session.commit()
    
    flash('预约已取消', 'success')
    return redirect(url_for('appointment.list'))
