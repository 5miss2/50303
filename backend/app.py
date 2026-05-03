from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(app)
    db.init_app(app)
    migrate.init_app(app, db)

    from routes.vessel_routes import vessel_bp
    from routes.report_routes import report_bp
    from routes.crew_routes import crew_bp
    from routes.catch_routes import catch_bp
    from routes.alert_routes import alert_bp
    from routes.berth_routes import berth_bp
    from routes.report_stat_routes import report_stat_bp

    app.register_blueprint(vessel_bp, url_prefix='/api/vessels')
    app.register_blueprint(report_bp, url_prefix='/api/reports')
    app.register_blueprint(crew_bp, url_prefix='/api/crew')
    app.register_blueprint(catch_bp, url_prefix='/api/catch')
    app.register_blueprint(alert_bp, url_prefix='/api/alerts')
    app.register_blueprint(berth_bp, url_prefix='/api/berths')
    app.register_blueprint(report_stat_bp, url_prefix='/api/statistics')

    @app.route('/')
    def index():
        return {'message': '渔船进出港报备系统 API 服务运行中'}

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
