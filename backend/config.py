import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'eduvision-super-secret-key-12345')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-super-secret-key-67890')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # Database configuration
    # By default, falls back to local SQLite so the project runs immediately.
    # To run on MySQL, set the DATABASE_URL environment variable, e.g.
    # DATABASE_URL=mysql+pymysql://username:password@localhost/eduvision_db
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 
        'sqlite:///' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eduvision.db')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload folder for files
    UPLOAD_FOLDER = os.environ.get(
        'UPLOAD_FOLDER', 
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    )
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit
    
    # Tesseract path override (if needed on windows, e.g., C:\Program Files\Tesseract-OCR\tesseract.exe)
    TESSERACT_CMD = os.environ.get('TESSERACT_CMD', '')
