from flask import Flask
from controllers.team_controller import team_bp

app = Flask(
    __name__,
    template_folder="views/templates",
    static_folder="static",
)

# Register blueprints
app.register_blueprint(team_bp)

if __name__ == "__main__":
    print("Starting Pokemon Counter Team Builder...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host="0.0.0.0", port=5000)
