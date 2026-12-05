"""
flask extension instances initialized in the application factory.

Authors: Isabella Eaton
"""

from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

login_manager.login_view = "main.coming_soon"
login_manager.login_message_category = "info"
