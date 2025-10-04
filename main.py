from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import os
from email.message import EmailMessage

# Flask will look for index.html in the same folder
app = Flask(__name__, template_folder='.')

FEEDBACK_FILE = "feedback.csv"
AGENT_NAME = "FeedbackPrioritizer"

# Default feedback
DEFAULT_FEEDBACK = [
    {"id": 1, "feedback": "App crashes when opening profile"},
    {"id": 2, "feedback": "Payment not working at checkout"},
    {"id": 3, "feedback": "Feature is confusing for new users"},
    {"id": 4, "feedback": "App is slow sometimes"},
    {"id": 5, "feedback": "Loved the new dark mode feature"},
    {"id": 6, "feedback": "Need more customization options"},
    {"id": 7, "feedback": "App crashes on login"},
    {"id": 8, "feedback": "Payment page takes too long to load"},
    {"id": 9, "feedback": "Feature request for dark theme"},
    {"id": 10, "feedback": "Love the simplicity of the new design"}
]

# Create default CSV if not exists
if not os.path.exists(FEEDBACK_FILE):
    pd.DataFrame(DEFAULT_FEEDBACK).to_csv(FEEDBACK_FILE, index=False)

# -----------------------------
# Priority classification
def classify_feedback(text):
    text = text.lower()
    if "crash" in text or "not working" in text or "payment" in text:
        return "Urgent"
    elif "slow" in text or "confusing" in text:
        return "Normal"
    else:
        return "Low"

# Key point extraction
def extract_key_point(text):
    text = text.lower()
    if "crash" in text:
        return "App crashes"
    elif "slow" in text:
        return "Slow performance"
    elif "not working" in text or "payment" in text:
        return "Payment issue"
    elif "confusing" in text:
        return "Feature confusion"
    elif "feature" in text:
        return "Feature request"
    elif "love" in text or "like" in text:
        return "Positive feedback"
    else:
        return "General feedback"

# Process CSV
def process_feedback(file_path):
    df = pd.read_csv(file_path)
    feedback_list = []
    for _, row in df.iterrows():
        feedback_list.append({
            "id": row["id"],
            "feedback": row["feedback"],
            "priority": classify_feedback(row["feedback"]),
            "key_point": extract_key_point(row["feedback"])
        })
    # Sort by priority: Urgent -> Normal -> Low
    feedback_list.sort(key=lambda x: {"Urgent":0,"Normal":1,"Low":2}[x["priority"]])
    return feedback_list

# Dummy email
def send_dummy_email(feedback_list):
    msg = EmailMessage()
    msg["Subject"] = "Weekly Feedback Prioritization"
    msg["From"] = "dummy@company.com"
    msg["To"] = "team@company.com"
    body = "Prioritized Feedback:\n\n"
    for item in feedback_list:
        body += f"{item['id']}: {item['feedback']} - {item['priority']} - {item['key_point']}\n"
    msg.set_content(body)
    print("=== Dummy Email Sent ===")
    print(msg)

# -----------------------------
@app.route("/", methods=["GET", "POST"])
def home():
    uploaded_file = "uploaded_feedback.csv"
    file_path = uploaded_file if os.path.exists(uploaded_file) else FEEDBACK_FILE

    # Handle upload/remove
    if request.method == "POST":
        if "upload" in request.form:
            file = request.files.get("feedback")
            if file:
                file.save(uploaded_file)
        elif "remove" in request.form:
            if os.path.exists(uploaded_file):
                os.remove(uploaded_file)
        return redirect(url_for("home"))

    # Process feedback
    feedback_list = process_feedback(file_path)

    # Priority filter
    priority_filter = request.args.get("priority", "All")
    if priority_filter != "All":
        feedback_list = [f for f in feedback_list if f["priority"] == priority_filter]

    # Send dummy email
    send_dummy_email(feedback_list)

    return render_template(
        "index.html",
        agent_name=AGENT_NAME,
        feedback_list=feedback_list,
        priority_filter=priority_filter,
        uploaded_exists=os.path.exists(uploaded_file)
    )

if __name__ == "__main__":
    # Use host="0.0.0.0" if running on Replit
    app.run(debug=True)
