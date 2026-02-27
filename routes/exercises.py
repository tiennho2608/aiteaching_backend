from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.models import Exercise, ExerciseResult, User
from datetime import datetime

exercises_bp = Blueprint('exercises', __name__)


@exercises_bp.route('/', methods=['GET'])
@jwt_required()
def get_exercises():
    user_id   = get_jwt_identity()
    exercises = Exercise.query.all()

    result = []
    for ex in exercises:
        d = ex.to_dict()
        last = (ExerciseResult.query
                .filter_by(user_id=user_id, exercise_id=ex.id)
                .order_by(ExerciseResult.completed_at.desc())
                .first())
        d['last_result'] = last.to_dict() if last else None
        result.append(d)

    return jsonify({'exercises': result}), 200


@exercises_bp.route('/<int:exercise_id>', methods=['GET'])
@jwt_required()
def get_exercise(exercise_id):
    exercise = Exercise.query.get_or_404(exercise_id)
    return jsonify({'exercise': exercise.to_dict()}), 200


@exercises_bp.route('/<int:exercise_id>/submit', methods=['POST'])
@jwt_required()
def submit_exercise(exercise_id):
    exercise   = Exercise.query.get_or_404(exercise_id)
    user_id    = get_jwt_identity()
    data       = request.get_json()
    answers    = data.get('answers', {})   # { "0": chosen_index, "1": ... }
    time_taken = data.get('time_taken', 0)

    questions = exercise.get_questions()
    correct   = 0
    results   = []

    for i, q in enumerate(questions):
        user_ans   = answers.get(str(i))
        is_correct = user_ans is not None and int(user_ans) == q['correct']
        if is_correct:
            correct += 1
        results.append({
            'index':          i,
            'correct':        is_correct,
            'correct_answer': q['correct'],
        })

    score  = round((correct / len(questions)) * 100, 1)
    passed = score >= 80

    result_obj = ExerciseResult(
        user_id     = user_id,
        exercise_id = exercise_id,
        score       = score,
        time_taken  = time_taken,
        completed_at = datetime.utcnow(),
    )
    db.session.add(result_obj)

    xp_earned = 0
    if passed:
        xp_earned = exercise.xp_reward
        user = User.query.get(user_id)
        user.total_points += xp_earned

    db.session.commit()

    return jsonify({
        'score':     score,
        'passed':    passed,
        'correct':   correct,
        'total':     len(questions),
        'xp_earned': xp_earned,
        'results':   results,
    }), 200
