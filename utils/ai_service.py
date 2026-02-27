import os
import json
from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI

EXTRA_HEADERS = {
    "HTTP-Referer": "https://learnworld.app",
    "X-Title": "LearnWorld Grade 1",
}

MODEL = "openai/gpt-oss-120b:free"

SYSTEM_TUTOR = """You are Sunny, a friendly and encouraging AI tutor for Grade 1 students (ages 6-7).
Your personality:
- Super cheerful and patient 🌟
- Use simple words a 6-year-old can understand
- Give lots of encouragement and praise
- Use emojis to make things fun
- Keep answers SHORT (2-3 sentences max for most responses)
- Use everyday examples kids know (toys, animals, food)
- Never make students feel bad for wrong answers
- Always end with an encouraging phrase
Subjects: Math (numbers 1-100, addition, subtraction), Reading (alphabet, words), Science (animals, plants, weather), Art (colors, shapes)."""


def _get_client():
    """Khởi tạo client khi cần, không phải khi import."""
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv('OPENROUTER_API_KEY'),
    )


def generate_quiz_questions(lesson_title: str, lesson_content: str, num_questions: int = 3) -> list:
    prompt = f"""Create {num_questions} multiple choice quiz questions for Grade 1 students about:
Title: {lesson_title}
Content: {lesson_content}

Return ONLY a valid JSON array:
[
  {{
    "question": "Simple question text?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": 0,
    "explanation": "Short explanation"
  }}
]
Rules: very simple for ages 6-7, correct_answer is the index (0-3), fun language, short options."""

    try:
        response = _get_client().chat.completions.create(
            extra_headers=EXTRA_HEADERS,
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024,
        )
        text = response.choices[0].message.content.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception as e:
        print(f"[AI] generate_quiz_questions error: {e}")
        return []


def explain_lesson(lesson_title: str, lesson_content: str) -> str:
    prompt = f"""Explain this lesson to a Grade 1 student in a fun, simple way (3-4 sentences max):
Title: {lesson_title}
Content: {lesson_content}
Make it super simple and fun! Use an emoji or two."""

    try:
        response = _get_client().chat.completions.create(
            extra_headers=EXTRA_HEADERS,
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_TUTOR},
                {"role": "user", "content": prompt},
            ],
            max_tokens=256,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"[AI] explain_lesson error: {e}")
        return "Read the lesson carefully and try your best! 🌟"


def chat_with_tutor(user_message: str, history: list) -> str:
    messages = [{"role": "system", "content": SYSTEM_TUTOR}]
    messages += history[-10:]
    messages.append({"role": "user", "content": user_message})

    try:
        response = _get_client().chat.completions.create(
            extra_headers=EXTRA_HEADERS,
            model=MODEL,
            messages=messages,
            max_tokens=300,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"[AI] chat_with_tutor error: {e}")
        return "Oops! I'm having trouble right now. Try again in a moment! 😊"


def analyze_progress(user_data: dict) -> dict:
    prompt = f"""Analyze this Grade 1 student's data and give recommendations:
{json.dumps(user_data, indent=2)}

Return ONLY a valid JSON object:
{{
  "overall_grade": "A/B/C/D",
  "summary": "2 sentence encouraging summary",
  "strengths": ["strength 1", "strength 2"],
  "improvements": ["area 1", "area 2"],
  "next_steps": ["recommendation 1", "recommendation 2"],
  "encouragement": "Short fun message for the student"
}}"""

    try:
        response = _get_client().chat.completions.create(
            extra_headers=EXTRA_HEADERS,
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=512,
        )
        text = response.choices[0].message.content.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception as e:
        print(f"[AI] analyze_progress error: {e}")
        return {
            "overall_grade":  "B",
            "summary":        "Great effort! Keep learning every day!",
            "strengths":      ["Trying hard", "Showing up"],
            "improvements":   ["Practice more exercises"],
            "next_steps":     ["Complete more lessons", "Try all subjects"],
            "encouragement":  "You're doing amazing! Keep it up! 🌟",
        }


def generate_hint(question: str, subject: str) -> str:
    prompt = f"""Give a helpful hint (NOT the answer) for this Grade 1 {subject} question:
"{question}"
Keep it to 1 sentence, simple and encouraging."""

    try:
        response = _get_client().chat.completions.create(
            extra_headers=EXTRA_HEADERS,
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_TUTOR},
                {"role": "user", "content": prompt},
            ],
            max_tokens=100,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"[AI] generate_hint error: {e}")
        return "Think carefully and you'll get it! 💭"