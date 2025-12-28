# Resume Parser API with AI-Powered Job Matching

Flask-based API that extracts structured data from resumes (PDF/DOCX) using Google's Gemini AI, generates vector embeddings, and matches resumes to job postings using semantic similarity.

## Features

- Resume parsing (PDF/DOCX) with AI extraction
- Vector embeddings for semantic search
- Automated job matching with similarity scores
- Local SQLite for testing, Supabase for production
- 8 diverse pre-configured job listings (IT, Marketing, Finance, Media, Sales, EdTech)

## Quick Start

### Option 1: Docker

```bash
# Copy and configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Build and run
docker-compose up --build
```

### Option 2: Local Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Run
python wsgi.py
```

## Configuration

The app uses SQLite by default (no setup needed). For production with Supabase:

1. Create project at [supabase.com](https://supabase.com)
2. Run `supabase_schema.sql` in SQL Editor
3. Set in `.env`:
   ```
   DATABASE_MODE=production
   SUPABASE_URL=your-url
   SUPABASE_KEY=your-key
   ```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/upload` | Upload and parse resume, get job matches |
| GET | `/api/resumes` | List all parsed resumes |
| GET | `/api/resumes/<id>` | Get specific resume |
| GET | `/api/resumes/<id>/job-matches` | Get job matches for a resume |

## Example Usage

### Upload Resume

```bash
curl -X POST http://localhost:5000/api/upload -F "file=@resume.pdf"
```

Response includes parsed data AND job matches:
```json
{
  "message": "Resume parsed successfully",
  "id": "uuid",
  "filename": "resume.pdf",
  "parsed_data": {
    "personal_information": {...},
    "experience": [...],
    "skills": [...],
    "education": [...],
    "projects": [...]
  },
  "job_matches": [
    {
      "job_id": "job-001",
      "title": "Python Backend Developer",
      "company": "TechCorp Solutions",
      "location": "Remote",
      "description": "...",
      "required_skills": ["Python", "Flask", "Docker", ...],
      "match_score": 87.45
    },
    ...
  ]
}
```

### Get Job Matches for Existing Resume

```bash
curl http://localhost:5000/api/resumes/<resume-id>/job-matches
```

## How It Works

1. **Text Extraction** - Extracts text from PDF/DOCX using pdfplumber/python-docx
2. **AI Parsing** - Gemini parses text into structured JSON (name, skills, experience, etc.)
3. **Embedding Generation** - Gemini creates 3072-dim vector embedding of resume
4. **Job Matching** - Calculates cosine similarity between resume and job embeddings
5. **Storage** - Saves to SQLite (local) or Supabase with pgvector (production)

## Pre-loaded Jobs

The system includes 8 diverse jobs for testing:
- Python Backend Developer (IT)
- Digital Marketing Manager (Marketing)
- Financial Analyst (Finance)
- Content Writer & Video Editor (Media/Creative)
- System Administrator (IT)
- Sales Executive - IT Services (Sales)
- Project Manager - Education Technology (EdTech)
- DevOps Engineer (IT)

## Project Structure

```
├── app/
│   ├── api/routes.py              # Flask endpoints
│   ├── core/config.py             # Environment config
│   └── services/
│       ├── text_extractor.py      # PDF/DOCX parsing
│       ├── resume_parser.py       # Gemini AI parsing
│       ├── embedding_service.py   # Vector embeddings
│       ├── job_matcher.py         # Job matching logic
│       └── database.py            # SQLite + Supabase support
├── wsgi.py                        # Entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── supabase_schema.sql            # Production DB schema
```

## Tech Stack

- **Flask** - Web framework
- **Google Gemini** - AI parsing + embeddings
- **SQLite** - Local vector database
- **Supabase + pgvector** - Production vector database
- **NumPy** - Vector similarity calculations

## Development

The database initializes automatically on first run. Resume data and embeddings persist in `resumes.db`.

For production deployment, use `DATABASE_MODE=production` and Supabase for scalability.
