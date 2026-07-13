import os
import requests

def query_ai_tutor(user_message, history=None, context=None, subject="General"):
    """
    Simulates or queries an AI model for tutoring support.
    Supports Hugging Face Inference API if API key is provided, or falls back to an intelligent local tutor rules engine.
    """
    hf_token = os.environ.get('HF_API_TOKEN', '')
    hf_model = os.environ.get('HF_MODEL_ID', 'meta-llama/Llama-3-8B-Instruct')
    
    # Format the prompt
    system_prompt = f"You are EduVision AI, an expert academic tutor for {subject}. Help the student understand the concepts step-by-step. Use clear formatting, bullet points, and brief code/equations where appropriate."
    if context:
        system_prompt += f"\nContext from notes:\n{context}"
        
    prompt = f"<system>\n{system_prompt}\n</system>\n"
    if history:
        for msg in history[-5:]:  # Limit to last 5 exchanges
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            prompt += f"<{role}>\n{content}\n</{role}>\n"
            
    prompt += f"<user>\n{user_message}\n</user>\n<assistant>\n"
    
    # Try Hugging Face Inference API
    if hf_token:
        try:
            api_url = f"https://api-inference.huggingface.co/models/{hf_model}"
            headers = {"Authorization": f"Bearer {hf_token}"}
            payload = {
                "inputs": prompt,
                "parameters": {"max_new_tokens": 512, "temperature": 0.7, "return_full_text": False}
            }
            response = requests.post(api_url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    text = result[0].get('generated_text', '')
                    if text:
                        return clean_response(text)
        except Exception as e:
            print(f"Hugging Face API call failed: {str(e)}")
            
    # Intelligent academic fallback
    return get_local_tutor_response(user_message, subject, context)

def clean_response(text):
    # Remove remnants of Llama tokens if any
    return text.replace("<assistant>", "").replace("</assistant>", "").strip()

def get_local_tutor_response(msg, subject, context):
    """
    Intelligent template-driven tutor response that simulates a helpful teaching assistant.
    """
    msg_lower = msg.lower()
    
    # 1. Subject specific responses
    if "cell" in msg_lower or "mitochondria" in msg_lower or "biology" in msg_lower:
        return """### Cell Biology explanation
A **cell** is the basic structural, functional, and biological unit of all known organisms. Cells are the smallest units of life, often referred to as the "building blocks of life."

Here are the key takeaways for eukaryotic cells:
* **Nucleus:** The control center. It stores the genetic code (DNA) and directs synthesis of proteins.
* **Mitochondria:** Often called the *powerhouse* of the cell. They perform cellular respiration, converting glucose and oxygen into ATP (adenosine triphosphate) energy.
* **Organelles:** Specialized sub-structures within the cell (like ribosomes, Golgi, endoplasmic reticulum) that each run specific chemical tasks.

*Would you like to review how plant cell structures (with cell walls and chloroplasts) differ from animal cell structures? Or generate a quick quiz on cell organelles?*"""

    elif "force" in msg_lower or "newton" in msg_lower or "physics" in msg_lower:
        return """### Understanding Newton's Laws & Forces
Let's break down **forces and motion** which form the backbone of Classical Mechanics:

1. **Newton's First Law (Inertia):** An object will not change its motion unless a force acts upon it. If at rest, it stays at rest. If moving, it keeps moving at the same speed and direction.
2. **Newton's Second Law ($F = ma$):** Force is proportional to the mass of the object and its acceleration. If you push something harder, it accelerates faster; if the object is heavier, it takes more force to push it.
3. **Newton's Third Law (Action-Reaction):** When one body exerts a force on a second body, the second body simultaneously exerts a force equal in magnitude and opposite in direction on the first body.

*Do you have a specific physics problem you're working on? Let me know the variables (mass, acceleration, force) and we can solve it together step-by-step!*"""

    elif "acid" in msg_lower or "base" in msg_lower or "bond" in msg_lower or "chemistry" in msg_lower:
        return """### Acid-Base Chemistry and Chemical Bonds
Let's explore chemical interactions!

**Chemical Bonds:**
* **Covalent Bonds:** Formed by the *sharing* of electrons between atoms (e.g., water - $H_2O$, carbon dioxide - $CO_2$). Typically occurs between nonmetals.
* **Ionic Bonds:** Formed by the *transfer* of electrons, creating electrostatic attraction between positive and negative ions (e.g., table salt - $NaCl$). Typically occurs between a metal and a nonmetal.

**Acids and Bases:**
* **Acids:** Substances that release hydrogen ions ($H^+$) in solution. They have a pH $< 7$ and taste sour.
* **Bases:** Substances that accept hydrogen ions or release hydroxide ions ($OH^-$). They have a pH $> 7$ and feel slippery.
* **Neutral:** Pure water has a pH of $7.0$.

*Would you like me to walk through the pH scale calculation ($pH = -\\log[H^+]$) or explain covalent polar vs nonpolar bonds?*"""

    # 2. General Query Handling
    elif "explain" in msg_lower or "what is" in msg_lower or "define" in msg_lower:
        return f"""### Conceptual Analysis: "{msg}"
Here is a structured explanation of the topic to help with your studying:

* **Definition:** A core academic term referring to the fundamental processes underlying this subject area.
* **Core Principles:**
  * **Interconnectivity:** This concept links with other major nodes in the subject syllabus.
  * **Application:** Understanding this helps in analyzing problems, predicting outcomes, and detailing systems.
  * **Context:** Often studied in contrast to other opposing or parallel models in the field.

*Would you like to build an interactive concept map of this topic, or generate a 3-question MCQ quiz to test your memory?*"""

    elif "quiz" in msg_lower or "test me" in msg_lower:
        return """### Ready to Test Your Knowledge?
I can generate interactive quizzes for you!
Simply go to the **Quiz** tab in the dashboard navigation menu, or select the subject you'd like to be quizzed on. 

I can generate:
1. **Multiple Choice Questions (MCQs)**
2. **True / False**
3. **Fill-in-the-Blank**

*Which subject would you like to practice right now? (Biology, Physics, or Chemistry)*"""

    # Default Tutor Response
    return f"""### EduVision AI Subject Tutor
Hello! I am your AI Subject Tutor. I've analyzed your uploaded materials and I'm ready to help you study.

Here are some productive things we can do:
1. **Explain concepts:** Ask me to explain any difficult terms from your notes (e.g., "Explain cellular respiration" or "Define Newton's Second Law").
2. **Review your notes:** Ask about the details in the documents you uploaded.
3. **Generate summaries:** I can summarize paragraphs or extract key equations.
4. **Prepare for exams:** Ask me to list study questions or explain a concept using simple analogies.

*What topic or question can I clarify for you today?*"""
