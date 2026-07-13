from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.models import db, UploadedFile, ConceptMap
from app.utils.concept_generator import generate_concept_map_from_text

concept_bp = Blueprint('concept', __name__)

@concept_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_map():
    data = request.get_json() or {}
    file_id = data.get('file_id')
    raw_text = data.get('text')
    
    if not file_id and not raw_text:
        return jsonify({'message': 'file_id or text is required'}), 400
        
    text_content = raw_text
    
    if file_id:
        uploaded_file = db.session.get(UploadedFile, int(file_id))
        if not uploaded_file:
            return jsonify({'message': 'File not found'}), 404
            
        if not uploaded_file.ocr_result:
            return jsonify({'message': 'OCR results not available for this file yet'}), 400
            
        text_content = uploaded_file.ocr_result.ocr_text
        
        # Check if map already exists
        existing_map = ConceptMap.query.filter_by(file_id=file_id).first()
        if existing_map:
            return jsonify(existing_map.to_dict()), 200
            
    # Generate nodes/links using NetworkX helper
    map_data = generate_concept_map_from_text(text_content)
    
    concept_map = None
    if file_id:
        concept_map = ConceptMap(
            file_id=file_id,
            map_json=map_data
        )
        db.session.add(concept_map)
        db.session.commit()
        
    return jsonify(concept_map.to_dict() if concept_map else {
        'file_id': None,
        'map_json': map_data,
        'created_at': None
    }), 201

@concept_bp.route('/file/<int:file_id>', methods=['GET'])
@jwt_required()
def get_map_by_file(file_id):
    concept_map = ConceptMap.query.filter_by(file_id=file_id).first()
    if not concept_map:
        return jsonify({'message': 'Concept map not generated yet for this file'}), 404
        
    return jsonify(concept_map.to_dict()), 200
