from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from models import Schedule, Package
from datetime import datetime, date, timedelta
from collections import defaultdict

schedule = Blueprint('schedule', __name__)

WEEKDAYS = {
    0: '周一',
    1: '周二',
    2: '周三',
    3: '周四',
    4: '周五',
    5: '周六',
    6: '周日'
}

TIME_SLOTS = [
    '08:00-09:00',
    '09:00-10:00',
    '10:00-11:00',
    '11:00-12:00',
    '14:00-15:00',
    '15:00-16:00',
    '16:00-17:00'
]

def get_week_dates(start_date, end_date, selected_weekdays, skip_weekend):
    dates = []
    current_date = start_date
    while current_date <= end_date:
        weekday = current_date.weekday()
        
        if skip_weekend and weekday in [5, 6]:
            current_date += timedelta(days=1)
            continue
        
        if selected_weekdays and str(weekday) not in selected_weekdays:
            current_date += timedelta(days=1)
            continue
        
        dates.append(current_date)
        current_date += timedelta(days=1)
    
    return dates

@schedule.route('/')
@login_required
def list():
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    today = date.today()
    show_history = request.args.get('history', 'false') == 'true'
    package_id = request.args.get('package_id', type=int)
    
    query = Schedule.query
    
    if not show_history:
        query = query.filter(Schedule.date >= today)
    
    if package_id:
        query = query.filter_by(package_id=package_id)
    
    schedules = query.order_by(Schedule.date.desc(), Schedule.time_slot).all()
    
    packages = Package.query.filter_by(is_active=True).all()
    
    stats = get_schedule_stats(package_id)
    
    return render_template('schedule/list.html', 
                         schedules=schedules, 
                         packages=packages,
                         show_history=show_history,
                         selected_package_id=package_id,
                         stats=stats,
                         weekdays=WEEKDAYS,
                         time_slots=TIME_SLOTS,
                         today=today)

@schedule.route('/preview', methods=['POST'])
@login_required
def preview():
    if not current_user.is_admin():
        return jsonify({'error': '权限不足'}), 403
    
    try:
        package_id = request.form.get('package_id', type=int)
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        time_slots = request.form.getlist('time_slots')
        total_slots = request.form.get('total_slots', type=int, default=10)
        skip_weekend = request.form.get('skip_weekend') == 'on'
        selected_weekdays = request.form.getlist('weekdays')
        
        if not start_date_str or not end_date_str:
            return jsonify({'error': '请选择日期范围'}), 400
        
        if not time_slots:
            return jsonify({'error': '请选择时间段'}), 400
        
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        today = date.today()
        
        if start_date < today:
            return jsonify({'error': '开始日期不能早于今天'}), 400
        
        if end_date < start_date:
            return jsonify({'error': '结束日期不能早于开始日期'}), 400
        
        dates = get_week_dates(start_date, end_date, selected_weekdays, skip_weekend)
        
        preview_data = []
        new_count = 0
        existing_count = 0
        
        for d in dates:
            for slot in time_slots:
                existing = Schedule.query.filter_by(
                    package_id=package_id,
                    date=d,
                    time_slot=slot
                ).first()
                
                preview_data.append({
                    'date': str(d),
                    'weekday': WEEKDAYS[d.weekday()],
                    'time_slot': slot,
                    'status': 'existing' if existing else 'new',
                    'total_slots': existing.total_slots if existing else total_slots,
                    'booked_slots': existing.booked_slots if existing else 0
                })
                
                if existing:
                    existing_count += 1
                else:
                    new_count += 1
        
        return jsonify({
            'success': True,
            'preview_data': preview_data,
            'new_count': new_count,
            'existing_count': existing_count,
            'total_count': len(preview_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@schedule.route('/add', methods=['POST'])
@login_required
def add():
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    package_id = request.form.get('package_id', type=int)
    start_date_str = request.form.get('start_date')
    end_date_str = request.form.get('end_date')
    time_slots = request.form.getlist('time_slots')
    total_slots = request.form.get('total_slots', type=int, default=10)
    skip_weekend = request.form.get('skip_weekend') == 'on'
    selected_weekdays = request.form.getlist('weekdays')
    
    if not start_date_str or not end_date_str:
        flash('请选择日期范围', 'danger')
        return redirect(url_for('schedule.list'))
    
    if not time_slots:
        flash('请选择时间段', 'danger')
        return redirect(url_for('schedule.list'))
    
    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        today = date.today()
        
        if start_date < today:
            flash('开始日期不能早于今天', 'danger')
            return redirect(url_for('schedule.list'))
        
        if end_date < start_date:
            flash('结束日期不能早于开始日期', 'danger')
            return redirect(url_for('schedule.list'))
        
        dates = get_week_dates(start_date, end_date, selected_weekdays, skip_weekend)
        
        if not dates:
            flash('所选日期范围内没有符合条件的日期', 'warning')
            return redirect(url_for('schedule.list'))
        
        added_count = 0
        for d in dates:
            for slot in time_slots:
                existing = Schedule.query.filter_by(
                    package_id=package_id,
                    date=d,
                    time_slot=slot
                ).first()
                
                if not existing:
                    schedule_item = Schedule(
                        package_id=package_id,
                        date=d,
                        time_slot=slot,
                        total_slots=total_slots,
                        booked_slots=0,
                        is_active=True
                    )
                    db.session.add(schedule_item)
                    added_count += 1
        
        db.session.commit()
        
        if added_count > 0:
            flash(f'号源配置成功！共添加 {added_count} 个号源', 'success')
        else:
            flash('号源已存在，无需重复配置', 'info')
        
    except Exception as e:
        db.session.rollback()
        flash(f'配置失败：{str(e)}', 'danger')
    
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
    
    if s.total_slots < s.booked_slots:
        flash(f'总号源数不能小于已预约数量（{s.booked_slots}）', 'danger')
        return redirect(url_for('schedule.list'))
    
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
    
    if s.booked_slots > 0:
        flash(f'该号源已有 {s.booked_slots} 个预约，无法删除', 'danger')
        return redirect(url_for('schedule.list'))
    
    s.is_active = False
    db.session.commit()
    
    flash('号源已停用', 'success')
    return redirect(url_for('schedule.list'))

@schedule.route('/batch_edit', methods=['POST'])
@login_required
def batch_edit():
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    schedule_ids = request.form.getlist('schedule_ids')
    action = request.form.get('action')
    
    if not schedule_ids:
        flash('请选择要操作的号源', 'warning')
        return redirect(url_for('schedule.list'))
    
    if action == 'activate':
        for sid in schedule_ids:
            s = Schedule.query.get(int(sid))
            if s:
                s.is_active = True
        db.session.commit()
        flash(f'已启用 {len(schedule_ids)} 个号源', 'success')
    
    elif action == 'deactivate':
        for sid in schedule_ids:
            s = Schedule.query.get(int(sid))
            if s:
                s.is_active = False
        db.session.commit()
        flash(f'已停用 {len(schedule_ids)} 个号源', 'success')
    
    elif action == 'update_slots':
        new_slots = request.form.get('new_slots', type=int)
        if new_slots and new_slots > 0:
            updated = 0
            for sid in schedule_ids:
                s = Schedule.query.get(int(sid))
                if s and new_slots >= s.booked_slots:
                    s.total_slots = new_slots
                    updated += 1
            db.session.commit()
            flash(f'已更新 {updated} 个号源的号源数量', 'success')
        else:
            flash('请输入有效的号源数量', 'danger')
    
    return redirect(url_for('schedule.list'))

def get_schedule_stats(package_id=None):
    today = date.today()
    
    query = Schedule.query
    if package_id:
        query = query.filter_by(package_id=package_id)
    
    future = query.filter(Schedule.date >= today).all()
    past = query.filter(Schedule.date < today).all()
    
    total_slots = sum(s.total_slots for s in future)
    booked_slots = sum(s.booked_slots for s in future)
    available_slots = total_slots - booked_slots
    
    active_count = sum(1 for s in future if s.is_active)
    full_count = sum(1 for s in future if s.available_slots() == 0 and s.is_active)
    
    package_stats = defaultdict(lambda: {
        'total': 0,
        'booked': 0,
        'available': 0,
        'active': 0
    })
    
    for s in future:
        pkg_name = s.package.name
        package_stats[pkg_name]['total'] += s.total_slots
        package_stats[pkg_name]['booked'] += s.booked_slots
        package_stats[pkg_name]['available'] += s.available_slots()
        if s.is_active:
            package_stats[pkg_name]['active'] += 1
    
    return {
        'future_count': len(future),
        'past_count': len(past),
        'total_slots': total_slots,
        'booked_slots': booked_slots,
        'available_slots': available_slots,
        'active_count': active_count,
        'full_count': full_count,
        'package_stats': dict(package_stats)
    }
