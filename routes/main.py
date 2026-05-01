from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Package, Appointment, Report

main = Blueprint('main', __name__)

@main.route('/')
@login_required
def index():
    if current_user.is_admin():
        return render_template('admin/dashboard.html')
    elif current_user.is_nurse():
        return render_template('nurse/dashboard.html')
    else:
        packages = Package.query.filter_by(is_active=True).all()
        appointments = Appointment.query.filter_by(
            user_id=current_user.id
        ).order_by(Appointment.created_at.desc()).limit(5).all()
        reports = Report.query.join(Appointment).filter(
            Appointment.user_id == current_user.id
        ).order_by(Report.created_at.desc()).limit(5).all()
        
        return render_template('patient/dashboard.html', 
                             packages=packages,
                             appointments=appointments,
                             reports=reports)
