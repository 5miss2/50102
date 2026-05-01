from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录'
    
    from models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    from routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from routes.package import package as package_blueprint
    app.register_blueprint(package_blueprint, url_prefix='/package')
    
    from routes.schedule import schedule as schedule_blueprint
    app.register_blueprint(schedule_blueprint, url_prefix='/schedule')
    
    from routes.appointment import appointment as appointment_blueprint
    app.register_blueprint(appointment_blueprint, url_prefix='/appointment')
    
    from routes.checkin import checkin as checkin_blueprint
    app.register_blueprint(checkin_blueprint, url_prefix='/checkin')
    
    from routes.triage import triage as triage_blueprint
    app.register_blueprint(triage_blueprint, url_prefix='/triage')
    
    from routes.report import report as report_blueprint
    app.register_blueprint(report_blueprint, url_prefix='/report')
    
    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
