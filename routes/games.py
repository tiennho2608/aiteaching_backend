from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.models import Game, GameScore, User
from datetime import datetime

games_bp = Blueprint('games', __name__)


@games_bp.route('/', methods=['GET'])
@jwt_required()
def get_games():
    games = Game.query.all()
    result = []
    for game in games:
        d = game.to_dict()
        top = (GameScore.query
               .filter_by(game_id=game.id)
               .order_by(GameScore.score.desc())
               .limit(5).all())
        d['top_scores'] = [s.to_dict() for s in top]
        result.append(d)
    return jsonify({'games': result}), 200


@games_bp.route('/<int:game_id>', methods=['GET'])
@jwt_required()
def get_game(game_id):
    user_id = get_jwt_identity()
    game    = Game.query.get_or_404(game_id)

    my_best = (GameScore.query
               .filter_by(user_id=user_id, game_id=game_id)
               .order_by(GameScore.score.desc())
               .first())

    leaderboard = (GameScore.query
                   .filter_by(game_id=game_id)
                   .order_by(GameScore.score.desc())
                   .limit(10).all())

    return jsonify({
        'game':        game.to_dict(),
        'my_best':     my_best.to_dict() if my_best else None,
        'leaderboard': [s.to_dict() for s in leaderboard],
    }), 200


@games_bp.route('/<int:game_id>/save-score', methods=['POST'])
@jwt_required()
def save_score(game_id):
    user_id   = get_jwt_identity()
    Game.query.get_or_404(game_id)
    score_val = request.get_json().get('score', 0)

    entry = GameScore(user_id=user_id, game_id=game_id, score=score_val, played_at=datetime.utcnow())
    db.session.add(entry)

    points_earned = min(score_val // 10, 50)
    user = User.query.get(user_id)
    user.total_points += points_earned

    db.session.commit()

    leaderboard = (GameScore.query
                   .filter_by(game_id=game_id)
                   .order_by(GameScore.score.desc())
                   .limit(5).all())

    return jsonify({
        'points_earned': points_earned,
        'leaderboard':   [s.to_dict() for s in leaderboard],
    }), 200


@games_bp.route('/leaderboard', methods=['GET'])
@jwt_required()
def global_leaderboard():
    top = User.query.order_by(User.total_points.desc()).limit(20).all()
    return jsonify({'leaderboard': [u.to_dict() for u in top]}), 200
