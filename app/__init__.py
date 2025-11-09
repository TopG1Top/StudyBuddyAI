from flask import Flask

def create_app():
    app=Flask(__name__)
    app.config['SECRET_KEY']='change-me'
    app.config['UPLOAD_FOLDER']='uploads'
    app.config['STORAGE_FOLDER']='storage'
    return app
