from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_socketio import SocketIO

app = Flask(__name__)
app.secret_key = 'ACBbafhahfawiwifiafkaj'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:123456@localhost/restaurantdb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True

db = SQLAlchemy(app=app)

login = LoginManager(app)
login.init_app(app)

login.login_view = "login_page"

socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="threading"
)