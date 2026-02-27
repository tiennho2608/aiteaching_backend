from flask import Flask
from flask_cors import CORS
from extensions import db, bcrypt, jwt
from dotenv import load_dotenv
import os

load_dotenv()


def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY']  = os.getenv('SECRET_KEY',  'dev-secret-key-please-change')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-please-change')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db_url = os.getenv('DATABASE_URL', 'sqlite:///grade1app.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url

    # SSL + pool settings for Aiven PostgreSQL
    if 'postgresql' in db_url or 'postgres' in db_url:
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'connect_args': {'sslmode': 'require'},
            'pool_pre_ping': True,
            'pool_recycle': 300,
            'pool_size': 5,
            'max_overflow': 10,
        }

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    with app.app_context():
        from routes.auth      import auth_bp
        from routes.lessons   import lessons_bp
        from routes.exercises import exercises_bp
        from routes.games     import games_bp
        from routes.progress  import progress_bp
        from routes.ai        import ai_bp
        from routes.schedule  import schedule_bp

        app.register_blueprint(auth_bp,      url_prefix='/api/auth')
        app.register_blueprint(lessons_bp,   url_prefix='/api/lessons')
        app.register_blueprint(exercises_bp, url_prefix='/api/exercises')
        app.register_blueprint(games_bp,     url_prefix='/api/games')
        app.register_blueprint(progress_bp,  url_prefix='/api/progress')
        app.register_blueprint(ai_bp,        url_prefix='/api/ai')
        app.register_blueprint(schedule_bp,  url_prefix='/api/schedule')

        db.create_all()

        from utils.seed import seed_data
        seed_data()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)