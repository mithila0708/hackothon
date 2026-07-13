from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, UploadedFile, QuizResult, Progress, Quiz

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/student', methods=['GET'])
@jwt_required()
def student_dashboard():
    current_user_id = int(get_jwt_identity())
    
    # 1. Subject-wise study hours and completion metrics
    progress_records = Progress.query.filter_by(user_id=current_user_id).all()
    
    # Seed default subjects if user is new
    if not progress_records:
        default_subjects = [
            Progress(user_id=current_user_id, subject='Biology', hours_spent=2.5, completion_percentage=35),
            Progress(user_id=current_user_id, subject='Physics', hours_spent=4.0, completion_percentage=50),
            Progress(user_id=current_user_id, subject='Chemistry', hours_spent=1.5, completion_percentage=20)
        ]
        db.session.add_all(default_subjects)
        db.session.commit()
        progress_records = default_subjects
        
    progress_data = [p.to_dict() for p in progress_records]
    
    # 2. Recent uploads
    recent_files = UploadedFile.query.filter_by(user_id=current_user_id).order_by(UploadedFile.uploaded_at.desc()).limit(5).all()
    files_data = [f.to_dict() for f in recent_files]
    
    # 3. Recent Quiz Scores
    recent_quiz_results = QuizResult.query.filter_by(user_id=current_user_id).order_by(QuizResult.completed_at.desc()).limit(5).all()
    quizzes_data = [q.to_dict() for q in recent_quiz_results]
    
    # 4. Aggregated stats
    total_hours = sum(p.hours_spent for p in progress_records)
    total_files = UploadedFile.query.filter_by(user_id=current_user_id).count()
    completed_quizzes = QuizResult.query.filter_by(user_id=current_user_id).count()
    
    average_score = 0
    if completed_quizzes > 0:
        total_score_pct = sum((r.score / r.max_score) * 100 for r in recent_quiz_results)
        average_score = int(total_score_pct / len(recent_quiz_results)) if recent_quiz_results else 0
        
    return jsonify({
        'progress': progress_data,
        'recent_files': files_data,
        'recent_quizzes': quizzes_data,
        'stats': {
            'total_study_hours': total_hours,
            'uploaded_documents': total_files,
            'completed_quizzes': completed_quizzes,
            'average_score': average_score
        }
    }), 200

@dashboard_bp.route('/admin', methods=['GET'])
@jwt_required()
def admin_dashboard():
    # Verify current user is an admin
    current_user_id = int(get_jwt_identity())
    admin_user = db.session.get(User, current_user_id)
    if not admin_user or admin_user.role != 'admin':
        return jsonify({'message': 'Access denied: Administrator role required'}), 403
        
    # Aggregate system statistics
    total_users = User.query.count()
    total_files = UploadedFile.query.count()
    total_quizzes = Quiz.query.count()
    total_results = QuizResult.query.count()
    
    users = User.query.order_by(User.created_at.desc()).all()
    recent_uploads = UploadedFile.query.order_by(UploadedFile.uploaded_at.desc()).limit(10).all()
    
    users_list = []
    for u in users:
        users_list.append({
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'role': u.role,
            'created_at': u.created_at.isoformat(),
            'file_count': UploadedFile.query.filter_by(user_id=u.id).count(),
            'quiz_count': QuizResult.query.filter_by(user_id=u.id).count()
        })
        
    recent_files_list = []
    for f in recent_uploads:
        user = db.session.get(User, f.user_id)
        recent_files_list.append({
            'id': f.id,
            'filename': f.filename,
            'file_type': f.file_type,
            'uploaded_at': f.uploaded_at.isoformat(),
            'username': user.username if user else 'Unknown'
        })
        
    return jsonify({
        'stats': {
            'total_users': total_users,
            'total_documents': total_files,
            'total_quizzes': total_quizzes,
            'total_quiz_attempts': total_results
        },
        'users': users_list,
        'recent_uploads': recent_files_list
    }), 200

@dashboard_bp.route('/admin/users/<int:user_id>/role', methods=['PUT'])
@jwt_required()
def admin_change_role(user_id):
    current_user_id = int(get_jwt_identity())
    admin_user = db.session.get(User, current_user_id)
    if not admin_user or admin_user.role != 'admin':
        return jsonify({'message': 'Access denied'}), 403
        
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
        
    data = request.get_json() or {}
    new_role = data.get('role')
    if new_role not in ['student', 'admin']:
        return jsonify({'message': 'Invalid role specification'}), 400
        
    user.role = new_role
    db.session.commit()
    return jsonify({'message': f'Role updated successfully for user {user.username}'}), 200

@dashboard_bp.route('/admin/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def admin_delete_user(user_id):
    current_user_id = int(get_jwt_identity())
    admin_user = db.session.get(User, current_user_id)
    if not admin_user or admin_user.role != 'admin':
        return jsonify({'message': 'Access denied'}), 403
        
    if user_id == current_user_id:
        return jsonify({'message': 'You cannot delete your own administrative account'}), 400
        
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
        
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': f'User {user.username} deleted successfully'}), 200
