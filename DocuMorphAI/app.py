from flask import Flask, request, jsonify
from flask_cors import CORS
from supabase import create_client
from docxtpl import DocxTemplate
import tempfile, os, uuid, requests, hashlib
import re

SUPABASE_URL = "https://rdinibasxtdlbfwyvlnv.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJkaW5pYmFzeHRkbGJmd3l2bG52Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDcyMzY3MTgsImV4cCI6MjA2MjgxMjcxOH0.Inc4xyuVBpWmnNLxuMVzD15--VdjqNQLpM6Z5d6OGzs"
HUGGINGFACE_TOKEN = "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"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

app = Flask(__name__)
CORS(app, origins=["http://localhost:5500"], supports_credentials=True)

# 💼 Business extractor
def extract_business_fields(text):
    return {
        "company_name": "TechNova Solutions Pvt. Ltd.",
        "company_author": "AI ChatX Team",
        "introduction": text[:300],
        "methodology": "Derived from data analysis and feedback.",
        "key_findings": "Performance improved 20% over last quarter.",
        "visual_data": "See Chart A and B.",
        "conclusion": text[-300:]
    }

# 🧠 Resume extractor
def extract_structured_resume_fields(text=None):
    return {
        "name": "Adrian King",
        "email": "adrian@example.com",
        "phone": "+91 9876543210",
        "website": "adrianking.dev",
        "objective": "To contribute to impactful software projects as a passionate full-stack developer.",
        "education": [
            {"degree": "B.Tech in CSE", "institution": "NIT Warangal", "year": "2024"},
            {"degree": "PUC", "institution": "ABC PU College", "year": "2020"}
        ],
        "experience": [
            {
                "title": "Software Intern",
                "company": "TechNova",
                "duration": "Jan 2024 – May 2024",
                "description": "Built Flask web applications and integrated Supabase for storage."
            },
            {
                "title": "Freelance Developer",
                "company": "Upwork",
                "duration": "2022 – 2023",
                "description": "Delivered 5+ frontend websites using React and Tailwind."
            }
        ],
        "projects": [
            {
                "name": "DocuMorph AI",
                "description": "An AI document formatting engine using GPT + Supabase."
            },
            {
                "name": "QuizMaster",
                "description": "An online quiz platform with timer, scores, and admin analytics."
            }
        ],
        "skills": ["Python", "JavaScript", "React", "Figma", "Git", "Flask", "Tailwind"]
    }

# 🧠 Template Type Router
def extract_structured_fields(template_path, text):
    if "resume" in template_path.lower():
        return extract_structured_resume_fields()
    elif "business" in template_path.lower():
        return extract_business_fields(text)
    else:
        return {}

# 📅 Download Template File
def download_template(template_path):
    url = f"{SUPABASE_URL}/storage/v1/object/public/templates/{template_path}"
    response = requests.get(url)
    if response.status_code != 200:
        raise Exception("Template download failed.")
    file_path = f"temp_{uuid.uuid4()}.docx"
    with open(file_path, "wb") as f:
        f.write(response.content)
    return file_path

@app.route('/format-doc', methods=['POST'])
def format_doc():
    try:
        data = request.json
        template_path = data['template_path']
        raw_text = data['raw_text']

        # Combine template path + raw text for hash to get unique file per template+content combo
        combined_str = template_path + "::" + raw_text
        content_hash = hashlib.md5(combined_str.encode('utf-8')).hexdigest()
        filename = f"{template_path.replace('/', '_')}_{content_hash}.docx"

        existing_files = supabase.storage.from_("formatted-docs").list()
        if any(f['name'] == filename for f in existing_files):
            print("♻️ Reusing existing file:", filename)
            public_url = supabase.storage.from_("formatted-docs").get_public_url(filename)
            return jsonify({"public_url": public_url})

        structured_data = extract_structured_fields(template_path, raw_text)
        if not structured_data:
            return jsonify({"error": "Structured data extraction failed"}), 400

        template_file = download_template(template_path)
        doc = DocxTemplate(template_file)
        doc.render(structured_data)

        output_path = f"{uuid.uuid4()}.docx"
        doc.save(output_path)

        try:
            with open(output_path, "rb") as f:
                result = supabase.storage.from_("formatted-docs").upload(filename, f)
                if result.get("error"):
                    raise Exception(result["error"])
        except Exception as e:
            if isinstance(e, dict) and e.get("statusCode") == 409:
                print("♻️ Duplicate upload, returning existing public URL")
            else:
                print("❌ Upload failed:", e)

        public_url = supabase.storage.from_("formatted-docs").get_public_url(filename)

        os.remove(template_file)
        os.remove(output_path)

        return jsonify({"public_url": public_url})

    except Exception as e:
        print("❌ Outer error:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
