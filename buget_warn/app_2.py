from flask import Flask
from flask_cors import CORS

from auth import auth_bp
from consume_api import consume_bp
from analysis import analysis_bp
from warning import warning_bp
from report import report_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(consume_bp, url_prefix="/api/consume")
app.register_blueprint(analysis_bp, url_prefix="/api/analysis")
app.register_blueprint(warning_bp, url_prefix="/api/warning")
app.register_blueprint(report_bp, url_prefix="/api/report")

if __name__ == '__main__':
    app.run(debug=True)



