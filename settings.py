import os
from flask_sqlalchemy import SQLAlchemy
import pymysql
pymysql.install_as_MySQLdb()
db = SQLAlchemy()


class Config:
    DEBUG = True
    SECRET_KEY = "www.ahip.cn"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'mysql://root:password@localhost:3306/house'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = True
