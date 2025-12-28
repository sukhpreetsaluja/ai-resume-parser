from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from app.core.config import Config
from app.services.text_extractor import TextExtractor
from app.services.resume_parser import ResumeParser
from app.services.embedding_service import EmbeddingService
from app.services.job_matcher import JobMatcher
from app.services.database import Database

api = Blueprint("api", __name__)


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in Config.ALLOWED_EXTENSIONS


@api.route("/health", methods=["GET"])
def health_check():
    """Simple health check endpoint."""
    return jsonify({"status": "ok"})


@api.route("/upload", methods=["POST"])
def upload_resume():
    """
    Upload and parse a resume file.

    Expects multipart/form-data with a 'file' field containing PDF or DOCX.

    Returns:
        JSON with parsed resume data and storage ID
    """
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": f"Invalid file type. Allowed: {', '.join(Config.ALLOWED_EXTENSIONS)}"
        }), 400

    # Check file size
    file_bytes = file.read()
    size_mb = len(file_bytes) / (1024 * 1024)

    if size_mb > Config.MAX_FILE_SIZE_MB:
        return jsonify({
            "error": f"File too large. Max size: {Config.MAX_FILE_SIZE_MB}MB"
        }), 400

    filename = secure_filename(file.filename)

    try:
        # Extract text from file
        raw_text = TextExtractor.extract(file_bytes, filename)

        if not raw_text.strip():
            return jsonify({"error": "Could not extract text from file"}), 422

        # Parse with AI
        parser = ResumeParser()
        parsed_data = parser.parse(raw_text)

        # Generate embedding for resume
        embedding_service = EmbeddingService()
        resume_embedding = embedding_service.generate_embedding(raw_text)

        # Store in database
        record = Database.save_resume(filename, raw_text, parsed_data, resume_embedding)

        # Match resume to jobs
        job_matcher = JobMatcher()
        job_matches = job_matcher.match_resume_to_jobs(resume_embedding)

        return jsonify({
            "message": "Resume parsed successfully",
            "id": record["id"],
            "filename": filename,
            "parsed_data": parsed_data,
            "job_matches": job_matches,
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    except Exception as e:
        # Show actual error in debug mode
        if Config.DEBUG:
            return jsonify({"error": str(e)}), 500
        return jsonify({"error": "Failed to process resume"}), 500


@api.route("/resumes", methods=["GET"])
def list_resumes():
    """Get all stored resumes."""
    resumes = Database.get_all_resumes()
    return jsonify({"resumes": resumes})


@api.route("/resumes/<resume_id>", methods=["GET"])
def get_resume(resume_id: str):
    """Get a specific resume by ID."""
    resume = Database.get_resume(resume_id)

    if not resume:
        return jsonify({"error": "Resume not found"}), 404

    return jsonify(resume)


@api.route("/resumes/<resume_id>/job-matches", methods=["GET"])
def get_job_matches(resume_id: str):
    """Get job matches for a specific resume."""
    resume = Database.get_resume(resume_id)

    if not resume:
        return jsonify({"error": "Resume not found"}), 404

    # Match resume to jobs using stored embedding
    job_matcher = JobMatcher()
    job_matches = job_matcher.match_resume_to_jobs(resume["embedding"])

    return jsonify({
        "resume_id": resume_id,
        "job_matches": job_matches,
    })
