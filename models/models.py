from extensions import db
from datetime import datetime
import json


class User(db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(50), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.String(20), default='student')
    total_points  = db.Column(db.Integer, default=0)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    progress         = db.relationship('LessonProgress', backref='user', lazy=True)
    exercise_results = db.relationship('ExerciseResult', backref='user', lazy=True)
    badges           = db.relationship('UserBadge',      backref='user', lazy=True)
    game_scores      = db.relationship('GameScore',      backref='user', lazy=True)
    chat_messages    = db.relationship('ChatMessage',    backref='user', lazy=True)
    schedules        = db.relationship('UserSchedule',   backref='user', lazy=True)
    daily_logs       = db.relationship('DailyLog',       backref='user', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'username': self.username, 'email': self.email,
            'role': self.role, 'total_points': self.total_points,
            'created_at': self.created_at.isoformat(),
        }


class Subject(db.Model):
    __tablename__ = 'subjects'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    icon        = db.Column(db.String(10))
    color       = db.Column(db.String(20))
    description = db.Column(db.Text)
    lessons     = db.relationship('Lesson', backref='subject', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'icon': self.icon,
            'color': self.color, 'description': self.description,
            'lesson_count': len(self.lessons),
        }


class Lesson(db.Model):
    __tablename__ = 'lessons'
    id          = db.Column(db.Integer, primary_key=True)
    subject_id  = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    title       = db.Column(db.String(200), nullable=False)
    content     = db.Column(db.Text, nullable=False)
    video_url   = db.Column(db.String(500))
    order       = db.Column(db.Integer, default=0)
    difficulty  = db.Column(db.Integer, default=1)
    xp_reward   = db.Column(db.Integer, default=10)
    lesson_type = db.Column(db.String(20), default='quiz')
    week_number = db.Column(db.Integer, default=1)

    quiz_questions = db.relationship('QuizQuestion',   backref='lesson', lazy=True)
    progress       = db.relationship('LessonProgress', backref='lesson', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'subject_id': self.subject_id,
            'title': self.title, 'content': self.content,
            'video_url': self.video_url, 'order': self.order,
            'difficulty': self.difficulty, 'xp_reward': self.xp_reward,
            'lesson_type': self.lesson_type, 'week_number': self.week_number,
        }


class QuizQuestion(db.Model):
    __tablename__ = 'quiz_questions'
    id              = db.Column(db.Integer, primary_key=True)
    lesson_id       = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    question        = db.Column(db.Text, nullable=False)
    options         = db.Column(db.Text, nullable=False)
    correct_answer  = db.Column(db.Integer, nullable=False)
    explanation     = db.Column(db.Text)
    is_ai_generated = db.Column(db.Boolean, default=False)

    def get_options(self):
        return json.loads(self.options)

    def to_dict(self, include_answer=False):
        data = {
            'id': self.id, 'lesson_id': self.lesson_id,
            'question': self.question, 'options': self.get_options(),
            'explanation': self.explanation, 'is_ai_generated': self.is_ai_generated,
        }
        if include_answer:
            data['correct_answer'] = self.correct_answer
        return data


class LessonProgress(db.Model):
    __tablename__ = 'lesson_progress'
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    lesson_id    = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    completed    = db.Column(db.Boolean, default=False)
    quiz_score   = db.Column(db.Float, default=0)
    attempts     = db.Column(db.Integer, default=0)
    completed_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id, 'user_id': self.user_id, 'lesson_id': self.lesson_id,
            'completed': self.completed, 'quiz_score': self.quiz_score,
            'attempts': self.attempts,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
        }


class Exercise(db.Model):
    __tablename__ = 'exercises'
    id         = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    title      = db.Column(db.String(200), nullable=False)
    type       = db.Column(db.String(50))
    questions  = db.Column(db.Text, nullable=False)
    xp_reward  = db.Column(db.Integer, default=20)
    results    = db.relationship('ExerciseResult', backref='exercise', lazy=True)

    def get_questions(self):
        return json.loads(self.questions)

    def to_dict(self):
        return {
            'id': self.id, 'subject_id': self.subject_id,
            'title': self.title, 'type': self.type,
            'questions': self.get_questions(), 'xp_reward': self.xp_reward,
        }


class ExerciseResult(db.Model):
    __tablename__ = 'exercise_results'
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    exercise_id  = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    score        = db.Column(db.Float, nullable=False)
    time_taken   = db.Column(db.Integer)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id, 'exercise_id': self.exercise_id,
            'score': self.score, 'time_taken': self.time_taken,
            'completed_at': self.completed_at.isoformat(),
        }


class Badge(db.Model):
    __tablename__ = 'badges'
    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(100), nullable=False)
    description     = db.Column(db.Text)
    icon            = db.Column(db.String(10))
    condition_type  = db.Column(db.String(50))
    condition_value = db.Column(db.Integer)
    users           = db.relationship('UserBadge', backref='badge', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'description': self.description,
            'icon': self.icon, 'condition_type': self.condition_type,
            'condition_value': self.condition_value,
        }


class UserBadge(db.Model):
    __tablename__ = 'user_badges'
    id        = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    badge_id  = db.Column(db.Integer, db.ForeignKey('badges.id'), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {'badge': self.badge.to_dict(), 'earned_at': self.earned_at.isoformat()}


class Game(db.Model):
    __tablename__ = 'games'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    icon        = db.Column(db.String(10))
    type        = db.Column(db.String(50))
    scores      = db.relationship('GameScore', backref='game', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'description': self.description,
            'icon': self.icon, 'type': self.type,
        }


class GameScore(db.Model):
    __tablename__ = 'game_scores'
    id        = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    game_id   = db.Column(db.Integer, db.ForeignKey('games.id'), nullable=False)
    score     = db.Column(db.Integer, nullable=False)
    played_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id, 'user_id': self.user_id, 'username': self.user.username,
            'game_id': self.game_id, 'score': self.score,
            'played_at': self.played_at.isoformat(),
        }


class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    role       = db.Column(db.String(20), nullable=False)
    content    = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {'role': self.role, 'content': self.content,
                'created_at': self.created_at.isoformat()}


class UserSchedule(db.Model):
    __tablename__ = 'user_schedules'
    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    mode          = db.Column(db.String(20), default='unlimited')
    start_date    = db.Column(db.Date, default=datetime.utcnow)
    total_weeks   = db.Column(db.Integer, default=35)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    schedule_json = db.Column(db.Text)

    def get_schedule(self):
        return json.loads(self.schedule_json) if self.schedule_json else {}

    def to_dict(self):
        return {
            'id': self.id, 'user_id': self.user_id, 'mode': self.mode,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'total_weeks': self.total_weeks,
            'schedule': self.get_schedule(),
            'created_at': self.created_at.isoformat(),
        }


class DailyLog(db.Model):
    __tablename__ = 'daily_logs'
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    log_date     = db.Column(db.Date, nullable=False)
    avg_score    = db.Column(db.Float, default=0)
    lessons_done = db.Column(db.Integer, default=0)
    total_xp     = db.Column(db.Integer, default=0)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def get_status(self):
        if self.avg_score >= 9:   return 'excellent'
        elif self.avg_score >= 7: return 'good'
        else:                     return 'poor'

    def to_dict(self):
        return {
            'id': self.id, 'user_id': self.user_id,
            'date': self.log_date.isoformat(),
            'avg_score': self.avg_score,
            'lessons_done': self.lessons_done,
            'total_xp': self.total_xp,
            'status': self.get_status(),
        }