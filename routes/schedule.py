from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.models import UserSchedule, DailyLog, Lesson, LessonProgress
from datetime import date, datetime
import json

schedule_bp = Blueprint('schedule', __name__)


@schedule_bp.route('/', methods=['GET'])
@jwt_required()
def get_schedule():
    user_id  = int(get_jwt_identity())
    schedule = UserSchedule.query.filter_by(user_id=user_id).first()
    if not schedule:
        return jsonify({'schedule': None}), 200
    return jsonify({'schedule': schedule.to_dict()}), 200


@schedule_bp.route('/set-mode', methods=['POST'])
@jwt_required()
def set_mode():
    user_id = int(get_jwt_identity())
    data    = request.get_json()
    mode    = data.get('mode', 'unlimited')

    schedule = UserSchedule.query.filter_by(user_id=user_id).first()
    if not schedule:
        schedule = UserSchedule(user_id=user_id, mode=mode, start_date=date.today())
        db.session.add(schedule)
    else:
        schedule.mode       = mode
        schedule.start_date = date.today()

    if mode == 'ai_schedule':
        schedule.schedule_json = json.dumps(_build_ai_schedule(), ensure_ascii=False)

    db.session.commit()
    return jsonify({'schedule': schedule.to_dict(), 'message': 'Đã lưu chế độ học!'}), 200


@schedule_bp.route('/calendar', methods=['GET'])
@jwt_required()
def get_calendar():
    user_id = int(get_jwt_identity())
    year    = request.args.get('year',  date.today().year,  type=int)
    month   = request.args.get('month', date.today().month, type=int)

    logs = DailyLog.query.filter_by(user_id=user_id).filter(
        db.extract('year',  DailyLog.log_date) == year,
        db.extract('month', DailyLog.log_date) == month,
    ).all()

    calendar_data = {log.log_date.day: log.to_dict() for log in logs}
    return jsonify({'year': year, 'month': month, 'days': calendar_data}), 200


@schedule_bp.route('/day/<int:day_number>', methods=['GET'])
@jwt_required()
def get_day_lessons(day_number):
    user_id  = int(get_jwt_identity())
    schedule = UserSchedule.query.filter_by(user_id=user_id).first()

    if not schedule or schedule.mode == 'unlimited':
        subject_id = request.args.get('subject_id', type=int)
        q = Lesson.query
        if subject_id:
            q = q.filter_by(subject_id=subject_id)
        lessons = q.order_by(Lesson.subject_id, Lesson.order).all()
    else:
        sched      = schedule.get_schedule()
        lesson_ids = sched.get(str(day_number), [])
        lessons    = Lesson.query.filter(Lesson.id.in_(lesson_ids)).all() if lesson_ids else []

    result = []
    for l in lessons:
        progress = LessonProgress.query.filter_by(user_id=user_id, lesson_id=l.id).first()
        d = l.to_dict()
        d['subject']  = l.subject.to_dict()
        d['progress'] = progress.to_dict() if progress else None
        result.append(d)

    return jsonify({'lessons': result, 'day': day_number}), 200


@schedule_bp.route('/update-daily', methods=['POST'])
@jwt_required()
def update_daily():
    user_id = int(get_jwt_identity())
    data    = request.get_json()
    score   = float(data.get('score', 0))
    xp      = int(data.get('xp', 0))
    today   = date.today()

    log = DailyLog.query.filter_by(user_id=user_id, log_date=today).first()
    if not log:
        log = DailyLog(user_id=user_id, log_date=today,
                       avg_score=score / 10, lessons_done=1, total_xp=xp)
        db.session.add(log)
    else:
        total_score   = log.avg_score * log.lessons_done + (score / 10)
        log.lessons_done += 1
        log.avg_score     = round(total_score / log.lessons_done, 2)
        log.total_xp     += xp
        log.updated_at    = datetime.utcnow()

    db.session.commit()
    return jsonify({'daily_log': log.to_dict()}), 200


def _build_ai_schedule():
    subjects_per_day = {
        0: ['Toán', 'Tiếng Việt', 'Tiếng Việt', 'Tiếng Việt'],
        1: ['Toán', 'Tiếng Việt', 'Tiếng Việt', 'Tự nhiên & Xã hội'],
        2: ['Toán', 'Tiếng Việt', 'Tiếng Việt', 'Âm nhạc & Mỹ thuật'],
        3: ['Toán', 'Tiếng Việt', 'Tiếng Việt', 'Đạo đức'],
        4: ['Toán', 'Tiếng Việt', 'Tiếng Việt', 'Hoạt động trải nghiệm'],
        5: ['Âm nhạc & Mỹ thuật', 'Hoạt động trải nghiệm'],
        6: [],
    }

    all_lessons = Lesson.query.order_by(Lesson.subject_id, Lesson.order).all()
    subject_queues = {}
    for l in all_lessons:
        name = l.subject.name
        if name not in subject_queues:
            subject_queues[name] = []
        subject_queues[name].append(l.id)

    pointers = {name: 0 for name in subject_queues}
    schedule = {}

    for day in range(1, 246):
        weekday      = (day - 1) % 7
        subjects_today = subjects_per_day.get(weekday, [])
        day_lessons  = []
        for subj_name in subjects_today:
            if subj_name in pointers and pointers[subj_name] < len(subject_queues.get(subj_name, [])):
                lesson_id = subject_queues[subj_name][pointers[subj_name]]
                day_lessons.append(lesson_id)
                pointers[subj_name] += 1
        if day_lessons:
            schedule[str(day)] = day_lessons

    return schedule