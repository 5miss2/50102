from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from models import Package, Schedule
from datetime import date

package = Blueprint('package', __name__)

@package.route('/')
@login_required
def list():
    packages = Package.query.filter_by(is_active=True).all()
    return render_template('package/list.html', packages=packages)

@package.route('/<int:package_id>')
@login_required
def detail(package_id):
    pkg = Package.query.get_or_404(package_id)
    today = date.today()
    schedules = Schedule.query.filter_by(
        package_id=package_id,
        is_active=True
    ).filter(Schedule.date >= today).order_by(Schedule.date, Schedule.time_slot).all()
    
    return render_template('package/detail.html', package=pkg, schedules=schedules)

@package.route('/admin')
@login_required
def admin_list():
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    packages = Package.query.order_by(Package.created_at.desc()).all()
    return render_template('package/admin_list.html', packages=packages)

@package.route('/admin/add', methods=['GET', 'POST'])
@login_required
def add():
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        pkg = Package(
            name=request.form.get('name'),
            description=request.form.get('description'),
            price=float(request.form.get('price', 0)),
            original_price=float(request.form.get('original_price', 0)) if request.form.get('original_price') else None,
            category=request.form.get('category'),
            suitable_gender=request.form.get('suitable_gender', 'all'),
            min_age=int(request.form.get('min_age', 0)),
            max_age=int(request.form.get('max_age', 150)),
            items=request.form.get('items'),
            notes=request.form.get('notes'),
            is_active=request.form.get('is_active') == 'on'
        )
        
        db.session.add(pkg)
        db.session.commit()
        
        flash('体检套餐添加成功', 'success')
        return redirect(url_for('package.admin_list'))
    
    return render_template('package/form.html', package=None)

@package.route('/admin/edit/<int:package_id>', methods=['GET', 'POST'])
@login_required
def edit(package_id):
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    pkg = Package.query.get_or_404(package_id)
    
    if request.method == 'POST':
        pkg.name = request.form.get('name')
        pkg.description = request.form.get('description')
        pkg.price = float(request.form.get('price', 0))
        pkg.original_price = float(request.form.get('original_price', 0)) if request.form.get('original_price') else None
        pkg.category = request.form.get('category')
        pkg.suitable_gender = request.form.get('suitable_gender', 'all')
        pkg.min_age = int(request.form.get('min_age', 0))
        pkg.max_age = int(request.form.get('max_age', 150))
        pkg.items = request.form.get('items')
        pkg.notes = request.form.get('notes')
        pkg.is_active = request.form.get('is_active') == 'on'
        
        db.session.commit()
        
        flash('体检套餐更新成功', 'success')
        return redirect(url_for('package.admin_list'))
    
    return render_template('package/form.html', package=pkg)

@package.route('/admin/delete/<int:package_id>')
@login_required
def delete(package_id):
    if not current_user.is_admin():
        flash('权限不足', 'danger')
        return redirect(url_for('main.index'))
    
    pkg = Package.query.get_or_404(package_id)
    pkg.is_active = False
    db.session.commit()
    
    flash('体检套餐已停用', 'success')
    return redirect(url_for('package.admin_list'))
