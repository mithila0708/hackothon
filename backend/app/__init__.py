import os
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.models import db, User

jwt = JWTManager()

def create_app(config_class=None):
    app = Flask(__name__)
    
    # Load configuration
    if config_class:
        app.config.from_object(config_class)
    else:
        from config import Config
        app.config.from_object(Config)
        
    # Ensure the upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize Extensions
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)
    jwt.init_app(app)
    
    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.ocr import ocr_bp
    from app.routes.ai import ai_bp
    from app.routes.concept import concept_bp
    from app.routes.quiz import quiz_bp
    from app.routes.dashboard import dashboard_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(ocr_bp, url_prefix='/api/ocr')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    app.register_blueprint(concept_bp, url_prefix='/api/concept')
    app.register_blueprint(quiz_bp, url_prefix='/api/quiz')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return {'status': 'healthy', 'message': 'EduVision AI API is running!'}, 200
        
    # Auto-create tables on startup (SQLite fallback convenience)
    with app.app_context():
        db.create_all()
        # Seed an admin user if not exists
        create_default_admin()
        
    return app

def create_default_admin():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@eduvision.ai',
            role='admin'
        )
        admin.set_password('AdminPassword123')
        db.session.add(admin)
        
        # Also seed a student user for easy testing
        student = User(
            username='student',
            email='student@eduvision.ai',
            role='student'
        )
        student.set_password('StudentPassword123')
        db.session.add(student)
        
        db.session.commit()
        print("Default seed accounts created: admin/AdminPassword123, student/StudentPassword123")
