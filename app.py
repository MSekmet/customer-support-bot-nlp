# app.py (proje kökünde)
from flask import Flask, render_template, request, jsonify
from bot.engine import respond, SessionState

app = Flask(__name__)
state = SessionState()  # basit demo için tek oturumluk state

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_text = data.get("message", "")
    result = respond(user_text, state)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
