from flask import Flask, request, render_template, send_file
import os
import PyPDF2
import docx
from fpdf import FPDF
from openai import OpenAI

# ----------------------------
# Flask app setup
app = Flask(__name__)

# ----------------------------
# Folders
UPLOAD_FOLDER = 'uploads'
REPORT_FOLDER = 'reports'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ----------------------------
# Usage counters
doc_count = 0
report_count = 0

# ----------------------------
# OpenAI API Key (replace with your real key)
client = OpenAI(api_key="YOUR_OPENAI_API_KEY")

# ----------------------------
# Functions
def extract_text(file_path):
    """Extract text from PDF, DOCX, or TXT"""
    text = ""
    if file_path.lower().endswith('.pdf'):
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    elif file_path.lower().endswith('.docx'):
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    else:  # TXT
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    return text


def check_contradictions(text_list):
    """Use OpenAI to find contradictions"""
    prompt = "You are an AI that finds contradictions among documents.\n"
    for i, text in enumerate(text_list):
        prompt += f"Document {i+1}:\n{text}\n\n"
    prompt += "List all contradictions clearly with explanations."

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    return response.choices[0].message.content


def save_report(contradictions, filenames):
    """Save contradictions to PDF"""
    global report_count
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Smart Doc Checker Report", ln=True, align="C")
    pdf.ln(10)
    pdf.cell(0, 10, f"Files Checked: {', '.join(filenames)}", ln=True)
    pdf.ln(5)
    pdf.multi_cell(0, 8, f"Contradictions:\n{contradictions}")
    report_path = os.path.join(REPORT_FOLDER, f"report_{report_count}.pdf")
    pdf.output(report_path)
    return report_path

# ----------------------------
# Routes
@app.route('/')
def index():
    global doc_count, report_count
    return render_template(
        'index.html',
        doc_count=doc_count,
        report_count=report_count,
        uploaded_files=[],
        contradictions=None,
        report_link=None
    )


@app.route('/upload', methods=['POST'])
def upload():
    global doc_count, report_count
    uploaded_files = request.files.getlist("docs")

    filenames = []
    texts = []

    for file in uploaded_files:
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(save_path)
        filenames.append(file.filename)
        texts.append(extract_text(save_path))

    doc_count += len(filenames)

    # AI contradiction check
    contradictions = check_contradictions(texts)
    report_count += 1

    # Save PDF report
    report_path = save_report(contradictions, filenames)

    return render_template(
        'index.html',
        doc_count=doc_count,
        report_count=report_count,
        uploaded_files=filenames,
        contradictions=contradictions,
        report_link=os.path.basename(report_path)  # only filename
    )


@app.route('/download/<path:filename>')
def download_report(filename):
    return send_file(os.path.join(REPORT_FOLDER, filename), as_attachment=True)

# ----------------------------
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
