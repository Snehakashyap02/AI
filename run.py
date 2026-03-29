"""Run the Flask application with SocketIO support"""
import os
from app import create_app, socketio

app = create_app(os.getenv('FLASK_ENV', 'development'))


if __name__ == '__main__':
    socketio.run(app, debug=True, host='127.0.0.1', port=5000, allow_unsafe_werkzeug=True)
