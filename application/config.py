import os
 
from sqlalchemy.engine import URL
 
 
class Config:
 
    SECRET_KEY = os.environ.get("SECRET_KEY")
 
    SQLALCHEMY_TRACK_MODIFICATIONS = False
 
    # Build a production MySQL URL safely.
    # URL.create handles special characters in passwords.
    db_user = os.environ.get("DB_USER")
    db_password = os.environ.get("DB_PASSWORD")
    db_host = os.environ.get("DB_HOST")
    db_port = os.environ.get("DB_PORT")
    db_name = os.environ.get("DB_NAME")
 
    if all([db_user, db_password, db_host, db_port, db_name]):
        SQLALCHEMY_DATABASE_URI = URL.create(
            drivername="mysql+pymysql",
            username=db_user,
            password=db_password,
            host=db_host,
            port=int(db_port),
            database=db_name
        )
    else:
        # Development fallback.
        SQLALCHEMY_DATABASE_URI = os.environ.get(
            "DATABASE_URL",
            "sqlite:///stockflow-dev.db"
        )
 
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
 
    WTF_CSRF_TIME_LIMIT = 3600
 
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
