import os
import re
import uuid
import requests
from collections import Counter
from flask import Flask, render_template, request, jsonify

import pdfplumber
from docx import Document

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

try:
    stopwords.words("turkish")
except LookupError:
    nltk.download("punkt")
    nltk.download("stopwords")


def extract_text_from_pdf(path: str) -> str:
    parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            parts.append(page.extract_text() or "")
    return "\n".join(parts)


def extract_text_from_docx(path: str) -> str:
    doc = Document(path)
    return "\n".join([p.text for p in doc.paragraphs])


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def summarize_frequency(text: str, ratio: float = 0.25) -> str:
    if not text:
        return ""

    sentences = sent_tokenize(text, language="turkish")
    if len(sentences) <= 2:
        return text

    sw = set(stopwords.words("turkish"))
    words = word_tokenize(text.lower())
    words = [w for w in words if w.isalpha() and w not in sw]

    if not words:
        return "Özet üretilemedi."

    freq = Counter(words)
    sent_scores = []

    for i, s in enumerate(sentences):
        s_words = word_tokenize(s.lower())
        s_words = [w for w in s_words if w.isalpha() and w not in sw]
        score = sum(freq.get(w, 0) for w in s_words)
        sent_scores.append((i, score, s))

    k = max(1, int(len(sentences) * ratio))
    top = sorted(sent_scores, key=lambda x: x[1], reverse=True)[:k]
    top_sorted = sorted(top, key=lambda x: x[0])

    return " ".join([t[2] for t in top_sorted])


@app.route("/", methods=["GET", "POST"])
def index():
    summary = ""
    preview = ""
    ratio = 0.25

    if request.method == "POST":
        file = request.files.get("file")
        ratio_raw = request.form.get("ratio", "0.25")

        try:
            ratio = float(ratio_raw)
            ratio = min(max(ratio, 0.1), 0.6)
        except:
            ratio = 0.25

        if file and file.filename:
            filename = file.filename
            ext = os.path.splitext(filename)[1].lower()

            if ext not in [".pdf", ".docx"]:
                summary = "Sadece PDF ve DOCX dosyaları desteklenmektedir."
                return render_template("index.html", summary=summary, preview="")

            unique_name = f"{uuid.uuid4()}_{filename}"
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
            file.save(save_path)

            if ext == ".pdf":
                text = extract_text_from_pdf(save_path)
            else:
                text = extract_text_from_docx(save_path)

            text = clean_text(text)
            preview = (text[:1200] + "...") if len(text) > 1200 else text
            summary = summarize_frequency(text, ratio=ratio)

    return render_template(
        "index.html",
        summary=summary,
        preview=preview,
        ratio=ratio
    )


@app.route("/rewrite", methods=["POST"])
def rewrite():
    data = request.get_json()
    sentence = data.get("sentence", "")
    style = data.get("style", "sade")

    if not sentence.strip():
        return jsonify({"result": "Boş bir cümle gönderildi."})

    if style == "sade":
        task = "Cümleyi daha sade ve anlaşılır hale getir."
    elif style == "akademik":
        task = "Cümleyi akademik bir dille yeniden yaz."
    elif style == "kisa":
        task = "Cümleyi anlamını bozmadan kısalt."
    else:
        task = "Cümleyi yeniden yaz."

 
    prompt = f"""
Aşağıdaki cümleyi verilen göreve göre yeniden yaz.

KURALLAR:
- SADECE Türkçe yaz
- SADECE tek cümle üret
- Açıklama yapma
- Başlık ekleme
- Orijinal cümleyi tekrar etme
- Tırnak işareti kullanma

Görev:
{task}

Cümle:
{sentence}
"""

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2
                }
            },
            timeout=60
        )

        ai_text = response.json().get("response", "").strip()
        return jsonify({"result": ai_text})

    except Exception as e:
        return jsonify({"result": f"AI bağlantı hatası: {str(e)}"})


if __name__ == "__main__":
    app.run(debug=True)
