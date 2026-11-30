"""
Simple calculator web app (single file).

- Takes user input (a name, two numbers, and an operation)
- Echoes that input back to the screen along with the result
- Ready to host publicly (see the notes at the bottom)

Run locally:
    pip install flask
    python app.py
Then open http://127.0.0.1:5000
"""

import math
import os
from flask import Flask, request, render_template_string

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Simple Calculator</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f6f8; margin: 0; padding: 24px; }
    .card { max-width: 440px; margin: 40px auto; background: #fff; padding: 28px;
            border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
    h1 { margin-top: 0; font-size: 1.6rem; }
    .instructions { color: #444; margin-bottom: 8px; }
    label { display: block; margin: 14px 0 4px; font-weight: bold; }
    input, select, button { width: 100%; padding: 10px; font-size: 1rem;
                            box-sizing: border-box; border: 1px solid #bbb; border-radius: 6px; }
    button { margin-top: 18px; background: #2563eb; color: #fff; border: none; cursor: pointer; }
    button:hover { background: #1d4ed8; }
    .result { margin-top: 24px; padding: 14px; background: #eef6ff; border-radius: 8px; }
    .error { margin-top: 24px; padding: 14px; background: #fdecea; color: #b42318; border-radius: 8px; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Simple Calculator</h1>
    <p class="instructions">Enter two numbers, choose an operation, and click Calculate.
       Your name is optional. Your input will be shown back to you with the result.</p>
    <form method="POST" action="/">
      <label for="name">Your name (optional)</label>
      <input type="text" id="name" name="name" value="{{ name }}" placeholder="e.g. Alex">

      <label for="num1">First number</label>
      <input type="text" id="num1" name="num1" value="{{ num1 }}" placeholder="e.g. 12" required>

      <label for="op">Operation</label>
      <select id="op" name="op">
        {% for symbol in ['+', '-', '*', '/'] %}
          <option value="{{ symbol }}" {% if symbol == op %}selected{% endif %}>{{ symbol }}</option>
        {% endfor %}
      </select>

      <label for="num2">Second number</label>
      <input type="text" id="num2" name="num2" value="{{ num2 }}" placeholder="e.g. 5" required>

      <button type="submit">Calculate</button>
    </form>

    {% if error %}
      <div class="error">{{ error }}</div>
    {% elif result is not none %}
      <div class="result">
        {% if name %}<p>Hello, <strong>{{ name }}</strong>!</p>{% endif %}
        <p>You entered: <strong>{{ num1 }} {{ op }} {{ num2 }}</strong></p>
        <p>Result: <strong>{{ result }}</strong></p>
      </div>
    {% endif %}
  </div>
</body>
</html>
"""


def calculate(a, op, b):
    """Return the result of a op b, or raise ValueError with a friendly message."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ValueError("You can't divide by zero.")
        return a / b
    raise ValueError("Unknown operation.")


def format_number(value):
    """Show whole numbers without a trailing .0 and round long decimals."""
    if value == int(value):
        return str(int(value))
    return str(round(value, 10))


@app.route("/", methods=["GET", "POST"])
def index():
    name = ""
    num1 = ""
    num2 = ""
    op = "+"
    result = None
    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        num1 = request.form.get("num1", "").strip()
        num2 = request.form.get("num2", "").strip()
        op = request.form.get("op", "+")

        try:
            a, b = float(num1), float(num2)
            if not (math.isfinite(a) and math.isfinite(b)):
                raise ValueError("invalid literal")
            result = format_number(calculate(a, op, b))
        except ValueError as exc:
            # float() failures and our own messages both land here
            message = str(exc)
            if message.startswith("could not convert") or "invalid literal" in message:
                message = "Please enter valid numbers (for example 12 or 3.5)."
            error = message
        except OverflowError:
            error = "That number is too large."

    # Jinja2 autoescapes everything in {{ ... }}, so echoed input is safe to display.
    return render_template_string(
        PAGE, name=name, num1=num1, num2=num2, op=op, result=result, error=error
    )


if __name__ == "__main__":
    # Hosting platforms set the PORT environment variable; default to 5000 locally.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)