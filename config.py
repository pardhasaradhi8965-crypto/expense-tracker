import os

SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
SQLALCHEMY_DATABASE_URI = os.getenv(
    'DATABASE_URL',
    'sqlite:///database.db'
)
SQLALCHEMY_TRACK_MODIFICATIONS = False
