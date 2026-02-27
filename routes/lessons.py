from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.models import Subject, Lesson, QuizQuestion, LessonProgress, UserBadge, Badge, User
from utils.ai_service import explain_lesson, generate_quiz_questions, generate_hint
from datetime import datetime
import json

lessons_bp = Blueprint('lessons', __name__)


# ── Subjects ──────────────────────────────────────────────
@lessons_bp.route('/subjects', methods=['GET'])
@jwt_required()
def get_subjects():
    subjects = Subject.query.all()
    return jsonify({'subjects': [s.to_dict() for s in subjects]}), 200


@lessons_bp.route('/subjects/<int:subject_id>', methods=['GET'])
@jwt_required()
def get_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    user_id = get_jwt_identity()

    lessons_data = []
    for lesson in sorted(subject.lessons, key=lambda l: l.order):
        progress = LessonProgress.query.filter_by(user_id=user_id, lesson_id=lesson.id).first()
        d = lesson.to_dict()
        d['progress'] = progress.to_dict() if progress else None
        lessons_data.append(d)

    result = subject.to_dict()
    result['lessons'] = lessons_data
    return jsonify({'subject': result}), 200


# ── Lessons ───────────────────────────────────────────────
@lessons_bp.route('/<int:lesson_id>', methods=['GET'])
@jwt_required()
def get_lesson(lesson_id):
    lesson  = Lesson.query.get_or_404(lesson_id)
    user_id = get_jwt_identity()
    progress = LessonProgress.query.filter_by(user_id=user_id, lesson_id=lesson_id).first()

    questions = [q.to_dict() for q in lesson.quiz_questions]  # no answers sent to client

    data = lesson.to_dict()
    data['subject'] = lesson.subject.to_dict()
    data['questions'] = questions
    data['progress'] = progress.to_dict() if progress else None
    return jsonify({'lesson': data}), 200


# ── AI: explain lesson ────────────────────────────────────
@lessons_bp.route('/<int:lesson_id>/explain', methods=['GET'])
@jwt_required()
def ai_explain(lesson_id):
    lesson      = Lesson.query.get_or_404(lesson_id)
    explanation = explain_lesson(lesson.title, lesson.content)
    return jsonify({'explanation': explanation}), 200


# ── AI: generate more quiz questions ─────────────────────
@lessons_bp.route('/<int:lesson_id>/generate-quiz', methods=['POST'])
@jwt_required()
def ai_generate_quiz(lesson_id):
    lesson    = Lesson.query.get_or_404(lesson_id)
    questions = generate_quiz_questions(lesson.title, lesson.content, num_questions=3)

    created = []
    for q in questions:
        new_q = QuizQuestion(
            lesson_id       = lesson_id,
            question        = q['question'],
            options         = json.dumps(q['options']),
            correct_answer  = q['correct_answer'],
            explanation     = q.get('explanation', ''),
            is_ai_generated = True,
        )
        db.session.add(new_q)
        db.session.flush()
        created.append(new_q.to_dict())

    db.session.commit()
    return jsonify({'created': created, 'count': len(created)}), 201


# ── AI: hint for a question ───────────────────────────────
@lessons_bp.route('/<int:lesson_id>/hint', methods=['POST'])
@jwt_required()
def get_hint(lesson_id):
    lesson   = Lesson.query.get_or_404(lesson_id)
    question = request.get_json().get('question', '')
    hint     = generate_hint(question, lesson.subject.name)
    return jsonify({'hint': hint}), 200


# ── Submit quiz ───────────────────────────────────────────
@lessons_bp.route('/<int:lesson_id>/submit-quiz', methods=['POST'])
@jwt_required()
def submit_quiz(lesson_id):
    lesson  = Lesson.query.get_or_404(lesson_id)
    user_id = get_jwt_identity()
    data    = request.get_json()
    answers = data.get('answers', {})   # { "question_id": chosen_index }

    questions = QuizQuestion.query.filter_by(lesson_id=lesson_id).all()
    if not questions:
        return jsonify({'error': 'No questions found'}), 400

    correct = 0
    results = []
    for q in questions:
        user_ans   = answers.get(str(q.id))
        is_correct = user_ans is not None and int(user_ans) == q.correct_answer
        if is_correct:
            correct += 1
        results.append({
            'question_id':    q.id,
            'correct':        is_correct,
            'correct_answer': q.correct_answer,
            'explanation':    q.explanation,
        })

    score  = round((correct / len(questions)) * 100, 1)
    passed = score >= 70

    # Update progress
    progress = LessonProgress.query.filter_by(user_id=user_id, lesson_id=lesson_id).first()
    if not progress:
        progress = LessonProgress(user_id=user_id, lesson_id=lesson_id)
        db.session.add(progress)

    progress.attempts  = (progress.attempts or 0) + 1
    progress.quiz_score = max(progress.quiz_score or 0, score)

    xp_earned = 0
    new_badges = []
    if passed and not progress.completed:
        progress.completed    = True
        progress.completed_at = datetime.utcnow()
        xp_earned = lesson.xp_reward
        user = User.query.get(user_id)
        user.total_points += xp_earned
        new_badges = _check_badges(user)

    db.session.commit()

    return jsonify({
        'score':      score,
        'passed':     passed,
        'correct':    correct,
        'total':      len(questions),
        'xp_earned':  xp_earned,
        'results':    results,
        'new_badges': new_badges,
        'progress':   progress.to_dict(),
    }), 200


# ── Helper: badge checker ─────────────────────────────────
def _check_badges(user):
    from models.models import LessonProgress, ExerciseResult
    existing = {ub.badge_id for ub in user.badges}
    badges   = Badge.query.all()

    lessons_done   = LessonProgress.query.filter_by(user_id=user.id, completed=True).count()
    exercises_done = ExerciseResult.query.filter_by(user_id=user.id).count()

    new_badges = []
    for badge in badges:
        if badge.id in existing:
            continue
        award = False
        if badge.condition_type == 'lessons'   and lessons_done   >= badge.condition_value: award = True
        if badge.condition_type == 'exercises' and exercises_done >= badge.condition_value: award = True
        if badge.condition_type == 'points'    and user.total_points >= badge.condition_value: award = True
        if award:
            ub = UserBadge(user_id=user.id, badge_id=badge.id)
            db.session.add(ub)
            new_badges.append(badge.to_dict())

    return new_badges
