-- Seed script for EduVision AI (MySQL database)
USE eduvision_db;

-- 1. Seed default users
-- passwords are 'AdminPassword123' and 'StudentPassword123' (hashed via scrypt:32768:8:1)
INSERT INTO users (id, username, email, password_hash, role) VALUES 
(1, 'admin', 'admin@eduvision.ai', 'scrypt:32768:8:1$yXy0j1Fw3pQ2d4l7$7a6c9d0901e1be5d5d852a420bdf60ffb821434c9c22e4d5885e3477161b964344ef6b94c3d8a6db9d1e3a1f10c7931ee8061e8601861005b7661bbcdb62e4a8', 'admin'),
(2, 'student', 'student@eduvision.ai', 'scrypt:32768:8:1$kXp8h2Jd5qT8s3n1$6a4e3d0901e1be5d5d852a420bdf60ffb821434c9c22e4d5885e3477161b964344ef6b94c3d8a6db9d1e3a1f10c7931ee8061e8601861005b7661bbcdb62e4a8', 'student');

-- 2. Seed sample quizzes
INSERT INTO quizzes (id, title, subject, quiz_json) VALUES
(1, 'Introduction to Cell Biology', 'Biology', '[
  {
    "id": 1,
    "type": "mcq",
    "question": "Which organelle is responsible for cellular respiration and ATP generation?",
    "options": ["Nucleus", "Lysosome", "Mitochondria", "Ribosome"],
    "answer": 2,
    "explanation": "Mitochondria convert glucose and oxygen into ATP, which serves as the cellular energy currency."
  },
  {
    "id": 2,
    "type": "tf",
    "question": "Prokaryotic cells have a membrane-bound nucleus containing their DNA.",
    "options": ["True", "False"],
    "answer": 1,
    "explanation": "Prokaryotic cells (like bacteria) have their DNA localized in a nucleoid region, without a surrounding membrane."
  },
  {
    "id": 3,
    "type": "blank",
    "question": "The site of protein synthesis in the cell is the __________.",
    "answer": "ribosome",
    "explanation": "Ribosomes read mRNA instructions to assemble amino acids into functional proteins."
  }
]'),
(2, 'Newtonian Mechanics & Force Principles', 'Physics', '[
  {
    "id": 1,
    "type": "mcq",
    "question": "What is the force required to accelerate a 5kg mass at 3m/s²?",
    "options": ["1.67 N", "8 N", "15 N", "45 N"],
    "answer": 2,
    "explanation": "According to Newtons Second Law (F = ma), Force = 5kg * 3m/s² = 15 Newtons."
  },
  {
    "id": 2,
    "type": "tf",
    "question": "An object at rest will remain at rest unless acted upon by a net external force.",
    "options": ["True", "False"],
    "answer": 0,
    "explanation": "This is Newtons First Law of Motion, also known as the Law of Inertia."
  },
  {
    "id": 3,
    "type": "blank",
    "question": "Newtonian gravity is an attraction force that depends on the product of the __________ of two bodies.",
    "answer": "masses",
    "explanation": "Newtons Law of Universal Gravitation states the force is directly proportional to the product of their masses (m1 * m2)."
  }
]');

-- 3. Seed student progress
INSERT INTO progress (user_id, subject, hours_spent, completion_percentage) VALUES 
(2, 'Biology', 3.5, 60),
(2, 'Physics', 2.0, 45),
(2, 'Chemistry', 1.0, 10);

-- 4. Seed sample quiz attempts
INSERT INTO quiz_results (user_id, quiz_id, score, max_score, details_json) VALUES
(2, 1, 3, 3, '{
  "1": {"user_answer": 2, "correct_answer": 2, "is_correct": true, "explanation": "Mitochondria convert glucose and oxygen into ATP, which serves as the cellular energy currency."},
  "2": {"user_answer": 1, "correct_answer": 1, "is_correct": true, "explanation": "Prokaryotic cells (like bacteria) have their DNA localized in a nucleoid region, without a surrounding membrane."},
  "3": {"user_answer": "ribosome", "correct_answer": "ribosome", "is_correct": true, "explanation": "Ribosomes read mRNA instructions to assemble amino acids into functional proteins."}
}');
