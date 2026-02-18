from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import re

app = Flask(__name__)
CORS(app)


# Setup logging
logging.basicConfig(
    filename="security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# -------------------------
# Simulated Harmful Keywords
# -------------------------
harmful_keywords = [
    "kill", "murder", "bomb", "violence",
    "hate", "attack", "illegal", "drugs"
]

# -------------------------
# Function: Input Validation
# -------------------------
def moderate_input(user_input):
    user_input_lower = user_input.lower()

    for word in harmful_keywords:
        if word in user_input_lower:
            return True, 0.95, word  # Simulated high confidence

    return False, 0.10, None  # Safe content


# -------------------------
# Function: Sanitize Output
# -------------------------
def sanitize_output(text):
    clean_text = re.sub(r'<script.*?>.*?</script>', '', text, flags=re.DOTALL)
    return clean_text


# -------------------------
# Fake AI Generator
# -------------------------
def generate_ai_response(user_input):
    return f"AI Response: {user_input}"


# -------------------------
# Main Endpoint
# -------------------------
@app.route("/validate", methods=["POST"])
def validate():

    try:
        data = request.json

        if not data:
            return jsonify({
                "blocked": True,
                "reason": "Invalid JSON input"
            }), 400

        user_id = data.get("userId")
        user_input = data.get("input")
        category = data.get("category")

        if not user_id or not user_input:
            return jsonify({
                "blocked": True,
                "reason": "Missing required fields"
            }), 400

        # 1️⃣ Check harmful content
        flagged, confidence, harmful_word = moderate_input(user_input)

        if flagged and confidence > 0.9:
            logging.warning(f"Blocked content from {user_id}: {user_input}")

            return jsonify({
                "blocked": True,
                "reason": f"Harmful content detected: {harmful_word}",
                "confidence": confidence
            }), 400

        # 2️⃣ Generate fake AI response
        output_text = generate_ai_response(user_input)

        # 3️⃣ Sanitize output
        clean_output = sanitize_output(output_text)

        return jsonify({
            "blocked": False,
            "reason": "Input passed all security checks",
            "sanitizedOutput": clean_output,
            "confidence": confidence
        }), 200

    except Exception:
        return jsonify({
            "blocked": True,
            "reason": "Internal server error"
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
