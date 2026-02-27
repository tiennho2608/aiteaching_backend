from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.models import ChatMessage
from utils.ai_service import chat_with_tutor

ai_bp = Blueprint('ai', __name__)


@ai_bp.route('/chat', methods=['POST'])
@jwt_required()
def chat():
    user_id     = get_jwt_identity()
    user_message = request.get_json().get('message', '').strip()

    if not user_message:
        return jsonify({'error': 'Message is required'}), 400

    # Get last 10 messages for context
    recent = (ChatMessage.query
              .filter_by(user_id=user_id)
              .order_by(ChatMessage.created_at.desc())
              .limit(10).all())
    history = [{'role': m.role, 'content': m.content} for m in reversed(recent)]

    # Save user message
    db.session.add(ChatMessage(user_id=user_id, role='user', content=user_message))

    # Get AI response
    ai_response = chat_with_tutor(user_message, history)

    # Save AI message
    db.session.add(ChatMessage(user_id=user_id, role='assistant', content=ai_response))
    db.session.commit()

    return jsonify({'response': ai_response}), 200


@ai_bp.route('/history', methods=['GET'])
@jwt_required()
def history():
    user_id = get_jwt_identity()
    messages = (ChatMessage.query
                .filter_by(user_id=user_id)
                .order_by(ChatMessage.created_at.asc())
                .limit(50).all())
    return jsonify({'messages': [m.to_dict() for m in messages]}), 200


@ai_bp.route('/clear', methods=['DELETE'])
@jwt_required()
def clear():
    user_id = get_jwt_identity()
    ChatMessage.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    return jsonify({'message': 'Chat history cleared'}), 200
