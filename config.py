import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    # CockroachDB connection string
    SQLALCHEMY_DATABASE_URI = 'cockroachdb://supraja:XS3F0ZUHD3Xn1kzlk-u38g@orbit-stoat-21306.j77.aws-ap-south-1.cockroachlabs.cloud:26257/defaultdb?sslmode=require'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
