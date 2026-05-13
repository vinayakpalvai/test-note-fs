from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///texts.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class TextNote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@app.route("/")
def home():
    return jsonify({"message": "Flask backend is running"})


@app.route("/texts", methods=["POST"])
def create_text():
    data = request.get_json()

    if not data or not data.get("content"):
        return jsonify({"error": "Content is required"}), 400

    new_text = TextNote(content=data["content"])
    db.session.add(new_text)
    db.session.commit()

    return jsonify({
        "message": "Text saved successfully",
        "text": {
            "id": new_text.id,
            "content": new_text.content
        }
    }), 201


@app.route("/texts", methods=["GET"])
def get_texts():
    texts = TextNote.query.order_by(TextNote.id.desc()).all()

    result = []
    for text in texts:
        result.append({
            "id": text.id,
            "content": text.content,
            "created_at": text.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify(result)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)