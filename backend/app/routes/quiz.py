from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, Quiz, QuizResult, UploadedFile, Progress
from datetime import datetime

quiz_bp = Blueprint('quiz', __name__)

def generate_mock_quiz_questions(text, subject="General"):
    """
    Intelligently generates distinct quiz questions (MCQs, True/False, Fill-in-the-blanks)
    matching the subject or text context.
    """
    text_lower = text.lower()
    
    # 1. Biology Quiz
    if "cell" in text_lower or "biology" in text_lower:
        return [
            {
                "id": 1,
                "type": "mcq",
                "question": "Which organelle is widely known as the 'powerhouse of the cell'?",
                "options": ["Nucleus", "Ribosome", "Mitochondria", "Golgi Apparatus"],
                "answer": 2, # Mitochondria
                "explanation": "Mitochondria convert nutrients into adenosine triphosphate (ATP), supplying energy to cellular processes."
            },
            {
                "id": 2,
                "type": "tf",
                "question": "Eukaryotic cells lack a membrane-bound nucleus.",
                "options": ["True", "False"],
                "answer": 1, # False
                "explanation": "Eukaryotes are defined by having a membrane-bound nucleus. Prokaryotes, like bacteria, lack one."
            },
            {
                "id": 3,
                "type": "blank",
                "question": "Ribosomes are primarily responsible for synthesizing __________ within the cell.",
                "answer": "proteins",
                "explanation": "Ribosomes translate mRNA transcripts into polypeptide chains during protein synthesis."
            }
        ]
        
    # 2. Physics Quiz
    elif "force" in text_lower or "physics" in text_lower or "mechanics" in text_lower:
        return [
            {
                "id": 1,
                "type": "mcq",
                "question": "Which law states that for every action, there is an equal and opposite reaction?",
                "options": ["Newton's First Law", "Newton's Second Law", "Newton's Third Law", "Law of Gravitation"],
                "answer": 2, # Third Law
                "explanation": "Newton's Third Law states that force interactions between two bodies are equal in magnitude and opposite in direction."
            },
            {
                "id": 2,
                "type": "tf",
                "question": "According to Newton's Second Law, acceleration is inversely proportional to the net force applied.",
                "options": ["True", "False"],
                "answer": 1, # False (it is directly proportional, F=ma)
                "explanation": "Newton's Second Law (a = F/m) states acceleration is directly proportional to force and inversely proportional to mass."
            },
            {
                "id": 3,
                "type": "blank",
                "question": "Kinetic energy is calculated using the formula KE = 0.5 * m * __________ squared.",
                "answer": "v",
                "explanation": "Kinetic energy depends on the mass (m) and the square of velocity (v)."
            }
        ]
        
    # 3. Chemistry Quiz
    elif "chem" in text_lower or "chemistry" in text_lower or "bond" in text_lower:
        return [
            {
                "id": 1,
                "type": "mcq",
                "question": "Which type of chemical bond involves the transfer of electrons from a metal to a nonmetal?",
                "options": ["Covalent Bond", "Ionic Bond", "Hydrogen Bond", "Metallic Bond"],
                "answer": 1, # Ionic
                "explanation": "Ionic bonds are formed by electrostatic attractions following electron transfers (e.g. NaCl)."
            },
            {
                "id": 2,
                "type": "tf",
                "question": "Acids release hydrogen ions (H+) and have a pH greater than 7 in aqueous solutions.",
                "options": ["True", "False"],
                "answer": 1, # False (pH is less than 7)
                "explanation": "Acids have a pH less than 7. Bases have a pH greater than 7."
            },
            {
                "id": 3,
                "type": "blank",
                "question": "The sharing of electron pairs between two atoms creates a __________ bond.",
                "answer": "covalent",
                "explanation": "Covalent bonds occur when nonmetal atoms share electrons to achieve stable shell configurations."
            }
        ]
        
    # 4. Default generic quiz
    return [
        {
            "id": 1,
            "type": "mcq",
            "question": "Which study technique combats the natural forgetting curve by spacing out review intervals?",
            "options": ["Passive Re-reading", "Spaced Repetition", "Cramming", "Mindless Highlighting"],
            "answer": 1, # Spaced Repetition
            "explanation": "Spaced repetition helps move concepts to long-term memory by challenging recall at specific timing intervals."
        },
        {
            "id": 2,
            "type": "tf",
            "question": "Active recall involves testing your memory rather than passively reviewing your notes.",
            "options": ["True", "False"],
            "answer": 0, # True
            "explanation": "Forcing your brain to retrieve knowledge strengthens memory pathways far more than passive re-reading."
        },
        {
            "id": 3,
            "type": "blank",
            "question": "EduVision AI maps relationships visually using interactive __________ diagrams.",
            "answer": "concept map",
            "explanation": "Concept maps show visual relationships (nodes and links) to aid structural cognitive indexing."
        }
    ]

@quiz_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_quiz():
    data = request.get_json() or {}
    file_id = data.get('file_id')
    subject = data.get('subject', 'General')
    raw_text = data.get('text', '')
    
    text_content = raw_text
    title = f"Quiz on {subject}"
    
    if file_id:
        uploaded_file = db.session.get(UploadedFile, int(file_id))
        if not uploaded_file:
            return jsonify({'message': 'File not found'}), 404
        if uploaded_file.ocr_result:
            text_content = uploaded_file.ocr_result.ocr_text
        title = f"Quiz: {uploaded_file.filename}"
        
    questions = generate_mock_quiz_questions(text_content, subject)
    
    # Save the generated quiz to the database
    quiz = Quiz(
        title=title,
        subject=subject,
        quiz_json=questions
    )
    db.session.add(quiz)
    db.session.commit()
    
    return jsonify(quiz.to_dict()), 201

@quiz_bp.route('/list', methods=['GET'])
@jwt_required()
def list_quizzes():
    quizzes = Quiz.query.order_by(Quiz.created_at.desc()).all()
    return jsonify([q.to_dict() for q in quizzes]), 200

@quiz_bp.route('/<int:quiz_id>', methods=['GET'])
@jwt_required()
def get_quiz(quiz_id):
    quiz = db.session.get(Quiz, quiz_id)
    if not quiz:
        return jsonify({'message': 'Quiz not found'}), 404
    return jsonify(quiz.to_dict()), 200

@quiz_bp.route('/submit', methods=['POST'])
@jwt_required()
def submit_quiz():
    current_user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    quiz_id = data.get('quiz_id')
    user_answers = data.get('answers', {})  # Dictionary of {question_id: user_answer}
    
    quiz = db.session.get(Quiz, quiz_id)
    if not quiz:
        return jsonify({'message': 'Quiz not found'}), 404
        
    score = 0
    questions = quiz.quiz_json
    max_score = len(questions)
    
    graded_details = {}
    
    for q in questions:
        q_id = str(q['id'])
        correct_ans = q['answer']
        user_ans = user_answers.get(q_id)
        
        is_correct = False
        
        # Grade based on question type
        if q['type'] == 'mcq':
            # MCQs match index
            if user_ans is not None and int(user_ans) == int(correct_ans):
                is_correct = True
        elif q['type'] == 'tf':
            # True/False matches option index (0 or 1)
            if user_ans is not None and int(user_ans) == int(correct_ans):
                is_correct = True
        elif q['type'] == 'blank':
            # Blanks match string ignoring cases/whitespace
            if user_ans and str(user_ans).strip().lower() == str(correct_ans).strip().lower():
                is_correct = True
                
        if is_correct:
            score += 1
            
        graded_details[q_id] = {
            'user_answer': user_ans,
            'correct_answer': correct_ans,
            'is_correct': is_correct,
            'explanation': q['explanation']
        }
        
    # Save the quiz result
    quiz_result = QuizResult(
        user_id=current_user_id,
        quiz_id=quiz.id,
        score=score,
        max_score=max_score,
        details_json=graded_details
    )
    db.session.add(quiz_result)
    
    # Update student progress statistics for the subject
    progress = Progress.query.filter_by(user_id=current_user_id, subject=quiz.subject).first()
    if not progress:
        progress = Progress(
            user_id=current_user_id,
            subject=quiz.subject,
            hours_spent=0.5,
            completion_percentage=min(100, int((score / max_score) * 100))
        )
        db.session.add(progress)
    else:
        # Increment active hours and adjust completion metric
        progress.hours_spent += 0.25
        progress.completion_percentage = min(100, int((progress.completion_percentage + (score / max_score) * 100) / 2))
        
    db.session.commit()
    
    return jsonify({
        'message': 'Quiz graded successfully',
        'result': quiz_result.to_dict()
    }), 201

@jwt_required()
@quiz_bp.route('/results', methods=['GET'])
def get_user_results():
    current_user_id = int(get_jwt_identity())
    results = QuizResult.query.filter_by(user_id=current_user_id).order_by(QuizResult.completed_at.desc()).all()
    return jsonify([r.to_dict() for r in results]), 200
