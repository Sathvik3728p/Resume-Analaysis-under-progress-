# 📄 ResumeAnalysis

**AI-powered resume analyzer built with Flask and Google Gemini.**

Upload your resume and get an ATS score, strengths, weaknesses and suggestions to improve it.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)

> 🚧 This project is a work in progress.

## ✨ Features

- 📤 Upload PDF, DOC or DOCX resumes (up to 5 MB)
- ⏳ Live progress screen while your resume is analyzed
- 🎯 ATS score out of 100
- 💪 Strengths and weaknesses
- 💡 Suggestions for improvement
- 🧹 Uploaded files are deleted after processing

## ⚙️ How It Works

```mermaid
flowchart LR
    A[Upload resume] --> B[Extract text]
    B --> C[Gemini AI analysis]
    C --> D[Results page]
```

## 🛠️ Tech Stack

| Part | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| AI | Google Gemini API |
| Text extraction | pdfplumber, python-docx |

## 🚀 Getting Started

**1. Clone the repository**

```bash
git clone https://github.com/Sathvik3728p/Resume-Analaysis.git
cd Resume-Analaysis
```

**2. Install the packages**

```bash
pip install -r requirements.txt
```

**3. Add your API key**

Create a file named `.env` with your key from [Google AI Studio](https://aistudio.google.com/apikey):

```
GEMINI_API_KEY=your_key_here
```

**4. Run the app**

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

> ℹ️ Reading old `.doc` files also needs [LibreOffice](https://www.libreoffice.org/) installed.

## 📁 Project Structure

```
├── app.py               # Flask routes and background jobs
├── analysis.py          # Text extraction
├── gemini_analysis.py   # Gemini AI analysis
├── test.py              # Quick AI test
├── requirements.txt
├── templates/           # HTML pages
└── static/              # CSS, JavaScript and images
```

## 🔮 Planned Improvements

- [ ] Better results page with category scores
- [ ] Downloadable PDF reports
- [ ] Mobile-friendly design

## 👤 Author

**Sathvik** · [@Sathvik3728p](https://github.com/Sathvik3728p)
