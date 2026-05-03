from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app)
    
    from app.routes import auth, books, orders, users
    app.register_blueprint(auth.bp, url_prefix='/api/auth')
    app.register_blueprint(books.bp, url_prefix='/api/books')
    app.register_blueprint(orders.bp, url_prefix='/api/orders')
    app.register_blueprint(users.bp, url_prefix='/api/users')
    
    return app
