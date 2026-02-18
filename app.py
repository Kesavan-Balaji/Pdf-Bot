import os
from flask import Flask, render_template, request, jsonify, session
from werkzeug.utils import secure_filename
from services.gemini_service import GeminiService

app = Flask(__name__)
app.secret_key = "glassmorphism_secret_key" # Required for sessions
app.config['UPLOAD_FOLDER'] = 'uploads'

# Initialize our 2026 Gemini Service
gemini = GeminiService()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    # Save locally first
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        # Upload to Google and get summary
        file_ref = gemini.upload_to_gemini(filepath, filename)
        summary = gemini.summarize_pdf(file_ref)
        
        # Store file URI in session so we can chat with it later
        session['active_file_uri'] = file_ref.uri
        
        return jsonify({
            "summary": summary,
            "filename": filename
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_query = data.get('query')
    file_uri = session.get('active_file_uri')

    if not file_uri:
        return jsonify({"error": "Please upload a PDF first"}), 400

    try:
        # Chat using the stored file reference
        response = gemini.chat_with_pdf(file_uri, user_query)
        return jsonify({"response": response})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True, port=5000)