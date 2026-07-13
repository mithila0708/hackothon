from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.utils.ai_client import query_ai_tutor

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/tutor', methods=['POST'])
@jwt_required()
def tutor_chat():
    data = request.get_json() or {}
    message = data.get('message')
    history = data.get('history', [])
    context = data.get('context', '')
    subject = data.get('subject', 'General')
    
    if not message:
        return jsonify({'message': 'Message is required'}), 400
        
    response_text = query_ai_tutor(
        user_message=message, 
        history=history, 
        context=context, 
        subject=subject
    )
    
    return jsonify({
        'response': response_text,
        'subject': subject
    }), 200
