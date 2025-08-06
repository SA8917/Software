# KavachApp/server/app.py

import logging
from flask import Flask
from flask_socketio import SocketIO
from KavachApp.server.routes import routes

app = Flask(__name__)

# Register Blueprints
app.register_blueprint(routes)

# Logging setup
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('socketio')

# SocketIO for future real-time functionality
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    logger=True,
    engineio_logger=True,
    async_mode='threading'
)

# Entry point to run Flask + SocketIO
if __name__ == '__main__':
    print("[INFO] Starting Kavach Flask server at http://localhost:5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
