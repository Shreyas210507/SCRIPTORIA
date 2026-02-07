from flask import Flask, request, jsonify, render_template, send_file
import requests
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
import textwrap
from docx import Document

app = Flask(__name__)


# -------------------------
# HOME PAGE
# -------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -------------------------
# AI CONTENT GENERATION
# -------------------------
@app.route("/generate_content", methods=["POST"])
def generate_content():
    data = request.json or {}

    storyline = data.get("storyline", "").strip()
    step = data.get("step", "").strip()
    tone = data.get("tone", "cinematic")
    director = data.get("director", "The Director")

    if not storyline:
        return jsonify({"screenplay": "⚠️ Please enter a valid story concept."})

    # --- PROMPT ENGINEERING ---
    base_instruction = f"You are a professional filmmaker. Tone: {tone}. Director: {director}."

    if step == "outline":
        prompt = f"{base_instruction} Create a 3-Act Film Outline (Setup, Confrontation, Resolution) for: {storyline}"
    elif step == "script":
        prompt = f"{base_instruction} Write a Screenplay Scene (Sluglines, Action, Dialogue) for: {storyline}. Use standard format."
    elif step == "characters":
        prompt = f"{base_instruction} Create detailed Character Profiles (Name, Role, Motivation, Flaw) for: {storyline}"
    elif step == "scenes":
        prompt = f"{base_instruction} Create a Scene-by-Scene Breakdown (Location, Time, Action Beat) for: {storyline}"
    elif step == "sound":
        prompt = f"{base_instruction} Create a Sound Design Plan (Score mood, Specific SFX, Ambience) for: {storyline}"
    else:
        prompt = f"{base_instruction} Expand on this idea: {storyline}"

    try:
        # Calling Ollama API
        # NOTE: Ensure 'granite4:micro' is pulled in Ollama, or change to 'llama3'
        ai_response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "granite4:micro",
                "prompt": prompt,
                "stream": False
            },
            timeout=300
        )

        if ai_response.status_code == 200:
            result = ai_response.json()
            ai_text = result.get("response", "").strip()
        else:
            ai_text = f"⚠️ AI Error: {ai_response.status_code}"

    except Exception as e:
        print(f"Error: {e}")
        ai_text = "❌ Connection Failed. Is Ollama running? (Try 'ollama run granite4:micro' in terminal)"

    return jsonify({"screenplay": ai_text})


# -------------------------
# DOWNLOAD HELPERS
# -------------------------
@app.route("/download_pdf", methods=["POST"])
def download_pdf():
    content = request.json.get("content", "")
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50
    p.setFont("Courier", 11)  # Courier is better for scripts

    lines = content.split('\n')
    for line in lines:
        wrapped = textwrap.wrap(line, 80)
        for w in wrapped:
            if y < 50:
                p.showPage()
                p.setFont("Courier", 11)
                y = height - 50
            p.drawString(50, y, w)
            y -= 14
    p.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="scriptoria_script.pdf", mimetype="application/pdf")


@app.route("/download_txt", methods=["POST"])
def download_txt():
    content = request.json.get("content", "")
    buffer = BytesIO(content.encode("utf-8"))
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="scriptoria_script.txt", mimetype="text/plain")


@app.route("/download_docx", methods=["POST"])
def download_docx():
    content = request.json.get("content", "")
    doc = Document()
    doc.add_heading('Scriptoria Screenplay', 0)

    # Simple formatting loop
    for line in content.split('\n'):
        doc.add_paragraph(line)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="scriptoria_script.docx",
                     mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document")


if __name__ == "__main__":
    app.run(debug=True, port=5000)