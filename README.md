This version includes a basic **webpage (HTML layout)** in addition to the Flask API.


Features:
1. Upload text documents through a simple web form.
2. Detect contradictions/overlaps automatically.
3. View conflicts in browser.
4. Monitor external URLs (policies, handbooks, etc.).


How to run:
- Create a virtualenv and install requirements: `pip install -r requirements.txt`.
- Download required NLTK data: run Python and call `import nltk; nltk.download('punkt')`.
- Start the app: `python app.py`.
- Open `http://127.0.0.1:5000/` in your browser.