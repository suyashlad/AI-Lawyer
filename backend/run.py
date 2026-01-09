from flask import Flask
from app.routes.api_route import chat_blueprint

def create_app():
    app = Flask(__name__)
    app.register_blueprint(chat_blueprint, url_prefix="/chat")
    return app

app = create_app()
