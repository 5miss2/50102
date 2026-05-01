from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from models import Report, ReportItem, Appointment, SMSRecord
from datetime import datetime
import random
import string

report = Blueprint('report', __name__)

def generate_report_no():
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=4))
    return f'BG{timestamp}{random_str}'

@report.route('/')
@login_required
def list():
    if current_user.is_admin() or current_user.is_doctor():
        reports = Report.query.order_by(Report.created_at.desc()).all()
    else:
        reports = Report.query.join(Appointment).filter(
            Appointment.user_id == current_user.id
        ).order_by(Report.created_at.desc()).all()
    
    return render_template('report/list.html', reports=reports)

@report.route('/<int:report_id>')
@login_required
def detail(report_id):
    report_obj = Report.query.get_or_404(report_id)
    
    if not current_user.is_admin() and not current_user.is_doctor():
        if report_obj.appointment.user_id != current_user.id:
            flash('权限不足', 'danger')
            return redirect(url_for('main.index'))
    
    report_obj.is_read = True
    db.session.commit()
    
    return render_template('report/detail.html', report=report_obj)

@report.route('/create/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def create(appointment_id):
    if not current_user.is_admin() and not current_user.is_doctor():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    appt = Appointment.query.get_or_404(appointment_id)
    
    existing_report = Report.query.filter_by(appointment_id=appointment_id).first()
    if existing_report:
        flash('该预约已有报告', 'warning')
        return redirect(url_for('report.detail', report_id=existing_report.id))
    
    if request.method == 'POST':
        report_no = generate_report_no()
        
        report_obj = Report(
            appointment_id=appointment_id,
            report_no=report_no,
            status='completed',
            summary=request.form.get('summary'),
            conclusion=request.form.get('conclusion'),
            suggestions=request.form.get('suggestions'),
            doctor_id=current_user.id,
            doctor_name=current_user.real_name
        )
        
        db.session.add(report_obj)
        db.session.flush()
        
        item_names = request.form.getlist('item_name[]')
        item_results = request.form.getlist('item_result[]')
        item_units = request.form.getlist('item_unit[]')
        item_references = request.form.getlist('item_reference[]')
        item_abnormal = request.form.getlist('item_abnormal[]')
        
        for i in range(len(item_names)):
            if item_names[i]:
                item = ReportItem(
                    report_id=report_obj.id,
                    item_name=item_names[i],
                    result=item_results[i],
                    unit=item_units[i],
                    reference_range=item_references[i],
                    is_abnormal=str(i) in item_abnormal
                )
                db.session.add(item)
        
        appt.status = 'completed'
        db.session.commit()
        
        sms_content = f'{appt.patient_name}您好，您的体检报告已出，报告编号：{report_no}。请登录系统查看详情。'
        sms = SMSRecord(
            appointment_id=appt.id,
            phone=appt.patient_phone,
            content=sms_content,
            sms_type='report_ready',
            status='sent',
            sent_at=datetime.utcnow()
        )
        db.session.add(sms)
        db.session.commit()
        
        flash('报告创建成功', 'success')
        return redirect(url_for('report.detail', report_id=report_obj.id))
    
    return render_template('report/form.html', appointment=appt)

@report.route('/edit/<int:report_id>', methods=['GET', 'POST'])
@login_required
def edit(report_id):
    if not current_user.is_admin() and not current_user.is_doctor():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    report_obj = Report.query.get_or_404(report_id)
    
    if request.method == 'POST':
        report_obj.summary = request.form.get('summary')
        report_obj.conclusion = request.form.get('conclusion')
        report_obj.suggestions = request.form.get('suggestions')
        
        existing_items = {item.id: item for item in report_obj.items}
        
        item_ids = request.form.getlist('item_id[]')
        item_names = request.form.getlist('item_name[]')
        item_results = request.form.getlist('item_result[]')
        item_units = request.form.getlist('item_unit[]')
        item_references = request.form.getlist('item_reference[]')
        item_abnormal = request.form.getlist('item_abnormal[]')
        
        submitted_ids = set()
        for i in range(len(item_names)):
            if item_names[i]:
                item_id_str = item_ids[i] if i < len(item_ids) else ''
                if item_id_str and item_id_str.isdigit():
                    item_id = int(item_id_str)
                    submitted_ids.add(item_id)
                    if item_id in existing_items:
                        existing_items[item_id].item_name = item_names[i]
                        existing_items[item_id].result = item_results[i]
                        existing_items[item_id].unit = item_units[i]
                        existing_items[item_id].reference_range = item_references[i]
                        existing_items[item_id].is_abnormal = str(i) in item_abnormal
                else:
                    item = ReportItem(
                        report_id=report_obj.id,
                        item_name=item_names[i],
                        result=item_results[i],
                        unit=item_units[i],
                        reference_range=item_references[i],
                        is_abnormal=str(i) in item_abnormal
                    )
                    db.session.add(item)
        
        for item_id, item in existing_items.items():
            if item_id not in submitted_ids:
                db.session.delete(item)
        
        db.session.commit()
        
        flash('报告更新成功', 'success')
        return redirect(url_for('report.detail', report_id=report_obj.id))
    
    return render_template('report/form.html', 
                         appointment=report_obj.appointment,
                         report=report_obj)
