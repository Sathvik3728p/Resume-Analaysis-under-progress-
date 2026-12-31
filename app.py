import os
import time
import uuid
import threading

from flask import (
    Flask, render_template, request, jsonify, redirect, url_for, abort
)

from analysis import extract_text
from gemini_analysis import analyze_resume



app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}
JOB_TTL_SECONDS = 60 * 60  # forget jobs after 1 hour


jobs = {}
jobs_lock = threading.Lock()


STEPS = [
    "Uploading Resume",
    "Extracting Information",
    "AI Resume Evaluation",
    "Generating Report",
]


def update_job(job_id, **changes):
    with jobs_lock:
        if job_id in jobs:
            jobs[job_id].update(changes)


def get_job(job_id):
    with jobs_lock:
        job = jobs.get(job_id)
        return job.copy() if job else None


def cleanup_jobs():
    cutoff = time.time() - JOB_TTL_SECONDS
    with jobs_lock:
        for job_id in [j for j, v in jobs.items() if v["created_at"] < cutoff]:
            del jobs[job_id]


def _score(value):
    try:
        return max(0, min(100, int(round(float(value)))))
    except (TypeError, ValueError):
        return 0


def _list(value):
    return [str(v) for v in value] if isinstance(value, list) else []


def normalize_result(raw):
    raw = raw if isinstance(raw, dict) else {}
    scores = raw.get("scores") if isinstance(raw.get("scores"), dict) else {}
    return {
        "ats_score": _score(raw.get("ats_score")),
        "headline": str(raw.get("headline") or "Analysis complete"),
        "summary": str(raw.get("summary") or ""),
        "scores": {
            "ats_compatibility": _score(scores.get("ats_compatibility")),
            "skills_match": _score(scores.get("skills_match")),
            "content_quality": _score(scores.get("content_quality")),
            "format_structure": _score(scores.get("format_structure")),
        },
        "strengths": _list(raw.get("strengths")),
        "weaknesses": _list(raw.get("weaknesses")),
        "suggestions": _list(raw.get("suggestions")),
    }


def process_resume(job_id, filepath):
    try:
        update_job(job_id, step=1, status="processing",
                   message="Extracting Information")
        resume_text = extract_text(filepath)

        if len(resume_text.split()) < 30:
            raise ValueError(
                "We couldn't read enough text from this file. "
                "If it's a PDF, it may be scanned or image-only. "
                "Please upload a text-based file."
            )

        update_job(job_id, step=2, message="AI Resume Evaluation")
        result = normalize_result(analyze_resume(resume_text))

        update_job(job_id, step=3, message="Generating Report")

        update_job(
            job_id,
            step=4,
            status="completed",
            message="Analysis Complete",
            result=result,
        )

    except ValueError as e:
        app.logger.warning("Resume rejected: %s", e)
        update_job(job_id, status="failed", message=str(e))

    except Exception:
        app.logger.exception("Resume analysis failed")
        update_job(
            job_id,
            status="failed",
            message="Resume analysis failed. Please try again.",
        )

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    cleanup_jobs()

    if "resume" not in request.files:
        return "No file uploaded", 400

    file = request.files["resume"]

    if file.filename == "":
        return "No file selected", 400

    ext = os.path.splitext(file.filename)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        return "Only PDF, DOC and DOCX files are allowed", 400

    job_id = uuid.uuid4().hex
    filepath = os.path.join(UPLOAD_FOLDER, f"{job_id}{ext}")
    file.save(filepath)

    with jobs_lock:
        jobs[job_id] = {
            "step": 1,
            "status": "processing",
            "message": "Uploading Resume Completed",
            "result": None,
            "created_at": time.time(),
        }

    thread = threading.Thread(
        target=process_resume, args=(job_id, filepath), daemon=True
    )
    thread.start()

    return redirect(url_for("analyzing", job_id=job_id))


@app.errorhandler(413)
def too_large(_):
    return "File is too large. Please upload a file under 5 MB.", 413


@app.route("/analyzing/<job_id>")
def analyzing(job_id):
    if get_job(job_id) is None:
        abort(404)
    return render_template("analyzing.html", job_id=job_id)


@app.route("/progress/<job_id>")
def progress(job_id):
    job = get_job(job_id)
    if job is None:
        return jsonify({"error": "Job not found"}), 404

    return jsonify({
        "step": job["step"],
        "status": job["status"],
        "message": job["message"],
        "total_steps": len(STEPS),
    })


@app.route("/results/<job_id>")
def results(job_id):
    job = get_job(job_id)
    if job is None:
        abort(404)

    if job["status"] != "completed":
        return redirect(url_for("analyzing", job_id=job_id))

    return render_template("results.html", r=job["result"])


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")