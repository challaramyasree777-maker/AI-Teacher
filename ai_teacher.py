import os
import json
from google import genai
from dotenv import load_dotenv


load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "gemini-flash-lite-latest"


def call_gemini(prompt):
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )
    return response.text


def clean_json(text):
    text = text.strip()

    if text.startswith("```"):
        text = text.replace("```json", "")
        text = text.replace("```", "")

    return text.strip()


def generate_lesson(
    topic,
    level,
    language,
    time_available,
    goal,
    material=""
):

    prompt = f"""
You are an expert human teacher.

Create a personalized lesson.

TOPIC:
{topic}

STUDENT LEVEL:
{level}

LANGUAGE:
{language}

AVAILABLE TIME:
{time_available}

LEARNING GOAL:
{goal}

SOURCE MATERIAL:
{material}

Follow this teaching process:

Understand
Plan
Explain
Demonstrate
Question
Evaluate
Adapt
Continue

If source material is provided, use it as the primary knowledge source.

Create exactly 4 lesson segments.

Each segment must contain:
- concept
- explanation
- example
- visual
- visual_type (formula, graph, process, comparison, code, timeline, diagram, or text)
- question

The question should test understanding.

Return ONLY valid JSON.

Format:

{{
  "title": "lesson title",
  "segments": [
    {{
      "concept": "concept",
      "explanation": "simple explanation",
      "example": "example",
      "visual": "description of useful visual",
      "visual_type": "formula, graph, process, comparison, code, timeline, diagram, or text",
      "question": "question",
      "expected_answer": "answer"
    }}
  ]
}}
"""

    result = call_gemini(prompt)

    return json.loads(clean_json(result))


def evaluate_answer(question, student_answer, expected_answer):

    prompt = f"""
You are a patient human teacher.

Question:
{question}

Expected concept/answer:
{expected_answer}

Student answer:
{student_answer}

Evaluate the student's understanding.

Return ONLY valid JSON.

Use:

{{
  "status": "correct OR partially_correct OR misconception",
  "score": 0,
  "feedback": "constructive feedback",
  "explanation": "explanation of the concept",
  "analogy": "simple alternative analogy",
  "example": "another simple example"
}}

Do not simply say the answer is wrong.
Identify the student's misunderstanding when possible.
"""

    result = call_gemini(prompt)

    return json.loads(clean_json(result))


def generate_quiz(topic, lesson_text, language):

    prompt = f"""
Create a short final assessment for this lesson.

Topic:
{topic}

Lesson:
{lesson_text}

Language:
{language}

Create 3 questions.

Return ONLY valid JSON:

{{
  "questions": [
    {{
      "question": "...",
      "answer": "..."
    }}
  ]
}}
"""

    result = call_gemini(prompt)

    return json.loads(clean_json(result))


def generate_report(topic, answers):

    prompt = f"""
You are an educational assessment expert.

Topic:
{topic}

Student performance:
{answers}

Create a learning report.

Return ONLY valid JSON:

{{
  "score": 0,
  "strengths": ["..."],
  "weak_areas": ["..."],
  "misconceptions": ["..."],
  "recommendation": "...",
  "next_topic": "..."
}}
"""

    result = call_gemini(prompt)

    return json.loads(clean_json(result))


def generate_adaptive_explanation(
    concept,
    student_answer,
    evaluation,
    language,
    expected_answer=""
):

    prompt = f"""
Act as a human teacher.

Concept:
{concept}

Expected answer:
{expected_answer}

Student answer:
{student_answer}

Evaluation:
{evaluation}

Language:
{language}

The student has difficulty understanding this concept.

Explain it again using:
1. simpler words
2. a different analogy
3. a new example
4. one short question to check understanding

Return ONLY valid JSON:

{{
  "explanation": "...",
  "analogy": "...",
  "example": "...",
  "check_question": "...",
  "expected_answer": "the key idea the student should include"
}}
"""

    result = call_gemini(prompt)

    return json.loads(clean_json(result))


def answer_follow_up(question, lesson_context, language):

    prompt = f"""
You are the same patient human teacher continuing a lesson.

LESSON CONTEXT:
{lesson_context}

STUDENT FOLLOW-UP QUESTION:
{question}

LANGUAGE:
{language}

Answer using the lesson context first. Be concise but educational. If the
context does not contain enough information, say so clearly instead of
inventing a fact. Include one small example when useful.

Return ONLY valid JSON:
{{
  "answer": "answer for the student",
  "check_question": "one short question to confirm understanding"
}}
"""

    result = call_gemini(prompt)

    return json.loads(clean_json(result))