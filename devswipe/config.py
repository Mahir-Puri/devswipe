import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'devswipe-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///devswipe.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False