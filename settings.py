from flask_sqlalchemy import SQLAlchemy
import pymysql
pymysql.install_as_MySQLdb()
db = SQLAlchemy()


class Config:
    DEBUG = True
    SECRET_KEY = "www.ahip.cn"
    SQLALCHEMY_DATABASE_URI = 'mysql://root:123456@:3306/house'

    SQLALCHEMY_TRACK_MODIFICATIONS = True