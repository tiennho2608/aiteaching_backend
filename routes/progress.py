from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.models import (LessonProgress, ExerciseResult, UserBadge,
                            Badge, Subject, Lesson, User)
from utils.ai_service import analyze_progress

progress_bp = Blueprint('progress', __name__)


@progress_bp.route('/', methods=['GET'])
@jwt_required()
def get_progress():
    user_id = get_jwt_identity()
    user    = User.query.get_or_404(user_id)

    lessons_done   = LessonProgress.query.filter_by(user_id=user_id, completed=True).count()
    total_lessons  = Lesson.query.count()
    ex_results     = ExerciseResult.query.filter_by(user_id=user_id).all()
    avg_score      = round(sum(r.score for r in ex_results) / len(ex_results), 1) if ex_results else 0
    badges         = UserBadge.query.filter_by(user_id=user_id).all()
    all_badges     = Badge.query.all()

    # Per-subject breakdown
    subjects     = Subject.query.all()
    subject_stats = []
    for s in subjects:
        total = Lesson.query.filter_by(subject_id=s.id).count()
        completed = (db.session.query(LessonProgress)
                     .join(Lesson)
                     .filter(Lesson.subject_id == s.id,
                             LessonProgress.user_id == user_id,
                             LessonProgress.completed == True)
                     .count())
        subject_stats.append({
            'subject':   s.to_dict(),
            'total':     total,
            'completed': completed,
            'pct':       round((completed / total * 100) if total > 0 else 0, 1),
        })

    return jsonify({
        'user':           user.to_dict(),
        'lessons_done':   lessons_done,
        'total_lessons':  total_lessons,
        'exercises_done': len(ex_results),
        'avg_score':      avg_score,
        'badges':         [ub.to_dict() for ub in badges],
        'all_badges':     [b.to_dict() for b in all_badges],
        'subject_stats':  subject_stats,
    }), 200


@progress_bp.route('/ai-analysis', methods=['GET'])
@jwt_required()
def ai_analysis():
    user_id = get_jwt_identity()
    user    = User.query.get_or_404(user_id)

    lessons_done = LessonProgress.query.filter_by(user_id=user_id, completed=True).count()
    ex_results   = ExerciseResult.query.filter_by(user_id=user_id).all()
    avg_score    = sum(r.score for r in ex_results) / len(ex_results) if ex_results else 0
    badges_count = UserBadge.query.filter_by(user_id=user_id).count()

    subjects = Subject.query.all()
    weak, strong = [], []
    for s in subjects:
        total = Lesson.query.filter_by(subject_id=s.id).count()
        completed = (db.session.query(LessonProgress)
                     .join(Lesson)
                     .filter(Lesson.subject_id == s.id,
                             LessonProgress.user_id == user_id,
                             LessonProgress.completed == True)
                     .count())
        pct = (completed / total * 100) if total > 0 else 0
        if pct >= 60:   strong.append(s.name)
        elif pct < 30:  weak.append(s.name)

    analysis = analyze_progress({
        'lessons_completed': lessons_done,
        'avg_quiz_score':    avg_score,
        'exercises_done':    len(ex_results),
        'total_points':      user.total_points,
        'badges_count':      badges_count,
        'weak_subjects':     weak,
        'strong_subjects':   strong,
    })

    return jsonify({'analysis': analysis}), 200
