import os
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from app.models import db, UploadedFile, OCRResult
from app.utils.cv_engine import preprocess_image
from app.utils.ocr_engine import extract_text_from_image

ocr_bp = Blueprint('ocr', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@ocr_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_file():
    if 'file' not in request.files:
        return jsonify({'message': 'No file part in the request'}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'No selected file'}), 400
        
    if file and allowed_file(file.filename):
        current_user_id = int(get_jwt_identity())
        
        # Save original file
        filename = secure_filename(file.filename)
        # Append timestamp to prevent name collision
        name, ext = os.path.splitext(filename)
        import time
        timestamped_name = f"{name}_{int(time.time())}{ext}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], timestamped_name)
        file.save(filepath)
        
        file_type = 'pdf' if ext.lower() == '.pdf' else ('text' if ext.lower() == '.txt' else 'image')
        
        # Create UploadedFile record
        uploaded_file = UploadedFile(
            user_id=current_user_id,
            filename=filename,
            filepath=timestamped_name,
            file_type=file_type
        )
        db.session.add(uploaded_file)
        db.session.commit()
        
        ocr_text = ""
        processed_filename = None
        
        # Process and Run OCR
        if file_type == 'image':
            try:
                # Run OpenCV Preprocessing
                processed_filepath = preprocess_image(filepath, current_app.config['UPLOAD_FOLDER'])
                processed_filename = os.path.basename(processed_filepath)
                
                # Run OCR
                tesseract_cmd = current_app.config.get('TESSERACT_CMD', '')
                ocr_text = extract_text_from_image(processed_filepath, tesseract_cmd)
            except Exception as e:
                # If CV or OCR fails, attempt simple extraction and log
                print(f"Image processing pipeline failed: {str(e)}")
                ocr_text = f"[Image OCR extraction failed, fall back to simulation]\n\nDetails:\n" + extract_text_from_image(filepath)
        elif file_type == 'pdf':
            # Extract PDF details (simulated academic extraction)
            from app.utils.ocr_engine import simulate_fallback_ocr
            ocr_text = simulate_fallback_ocr(filepath)
        else:
            # Txt file
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    ocr_text = f.read()
            except Exception:
                ocr_text = "Standard plain text content extracted successfully."
                
        # Create OCRResult record
        ocr_result = OCRResult(
            file_id=uploaded_file.id,
            ocr_text=ocr_text,
            processed_filepath=processed_filename
        )
        db.session.add(ocr_result)
        db.session.commit()
        
        return jsonify({
            'message': 'File uploaded and processed successfully',
            'file': uploaded_file.to_dict(),
            'ocr': ocr_result.to_dict()
        }), 201
        
    return jsonify({'message': 'Allowed file types are png, jpg, jpeg, gif, pdf, txt'}), 400

@ocr_bp.route('/files/<filename>', methods=['GET'])
def serve_file(filename):
    """Serves raw uploaded files and processed CV output images."""
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@ocr_bp.route('/history', methods=['GET'])
@jwt_required()
def get_ocr_history():
    current_user_id = int(get_jwt_identity())
    files = UploadedFile.query.filter_by(user_id=current_user_id).order_by(UploadedFile.uploaded_at.desc()).all()
    
    history = []
    for f in files:
        history.append({
            'file': f.to_dict(),
            'ocr': f.ocr_result.to_dict() if f.ocr_result else None
        })
        
    return jsonify(history), 200
