import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hospital-checkup-secret-key-2024'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'checkup.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    SMS_SERVICE_ENABLED = False
    SMS_ACCESS_KEY = os.environ.get('SMS_ACCESS_KEY') or ''
    SMS_SECRET_KEY = os.environ.get('SMS_SECRET_KEY') or ''
    
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    @staticmethod
    def init_app(app):
        pass
