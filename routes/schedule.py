from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from models import Schedule, Package
from datetime import datetime, date, timedelta

schedule = Blueprint('schedule', __name__)

@schedule.route('/')
@login_required
def list():
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    today = date.today()
    schedules = Schedule.query.filter(
        Schedule.date >= today
    ).order_by(Schedule.date, Schedule.time_slot).all()
    
    packages = Package.query.filter_by(is_active=True).all()
    return render_template('schedule/list.html', schedules=schedules, packages=packages)

@schedule.route('/add', methods=['POST'])
@login_required
def add():
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    package_id = request.form.get('package_id', type=int)
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    time_slots = request.form.getlist('time_slots')
    total_slots = request.form.get('total_slots', type=int, default=10)
    
    if not start_date or not end_date:
        flash('请选择日期范围', 'danger')
        return redirect(url_for('schedule.list'))
    
    if not time_slots:
        flash('请选择时间段', 'danger')
        return redirect(url_for('schedule.list'))
    
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    current_date = start
    while current_date <= end:
        for slot in time_slots:
            existing = Schedule.query.filter_by(
                package_id=package_id,
                date=current_date,
                time_slot=slot
            ).first()
            
            if not existing:
                schedule_item = Schedule(
                    package_id=package_id,
                    date=current_date,
                    time_slot=slot,
                    total_slots=total_slots,
                    booked_slots=0,
                    is_active=True
                )
                db.session.add(schedule_item)
        
        current_date += timedelta(days=1)
    
    db.session.commit()
    flash('号源配置成功', 'success')
    return redirect(url_for('schedule.list'))

@schedule.route('/edit/<int:schedule_id>', methods=['POST'])
@login_required
def edit(schedule_id):
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    s = Schedule.query.get_or_404(schedule_id)
    s.total_slots = request.form.get('total_slots', type=int, default=10)
    s.is_active = request.form.get('is_active') == 'on'
    
    db.session.commit()
    flash('号源更新成功', 'success')
    return redirect(url_for('schedule.list'))

@schedule.route('/delete/<int:schedule_id>')
@login_required
def delete(schedule_id):
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    s = Schedule.query.get_or_404(schedule_id)
    s.is_active = False
    db.session.commit()
    
    flash('号源已停用', 'success')
    return redirect(url_for('schedule.list'))
