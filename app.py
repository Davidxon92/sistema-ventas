import os
from flask import Flask
from api.routes import api_bp
from api.views import views_bp
from database import init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "sales_system_secret_2024")

# Registrar blueprints
app.register_blueprint(api_bp, url_prefix="/api")
app.register_blueprint(views_bp)

# Inicializar base de datos al arrancar
with app.app_context():
    init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
