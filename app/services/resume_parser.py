import json
import google.generativeai as genai
from app.core.config import Config


PARSING_PROMPT = """You are a resume parser. Extract structured information from the following resume text.

Return a JSON object with these exact keys:
- personal_information: object with name, email, phone, location, linkedin (if available)
- experience: array of objects, each with company, title, duration, description
- skills: array of skill strings
- education: array of objects, each with institution, degree, field, year
- projects: array of objects, each with name, description, technologies (array)

If a field is not found in the resume, use null for single values or empty arrays for lists.
Only return valid JSON, no markdown formatting or explanation.

Resume text:
{resume_text}
"""


class ResumeParser:
    """Uses Gemini to parse resume text into structured data."""

    def __init__(self):
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel("gemini-3-flash-preview")

    def parse(self, resume_text: str) -> dict:
        """
        Parse resume text into structured JSON using Gemini.

        Args:
            resume_text: Raw text extracted from resume

        Returns:
            Dictionary with parsed resume fields

        Raises:
            ValueError: If AI response cannot be parsed as JSON
        """
        prompt = PARSING_PROMPT.format(resume_text=resume_text)

        response = self.model.generate_content(prompt)
        raw_response = response.text.strip()

        # Sometimes Gemini wraps JSON in markdown code blocks
        if raw_response.startswith("```"):
            lines = raw_response.split("\n")
            # Remove first and last lines (the ``` markers)
            raw_response = "\n".join(lines[1:-1])

        try:
            parsed = json.loads(raw_response)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse AI response as JSON: {e}")

        # Ensure all expected keys exist
        return self._normalize_output(parsed)

    def _normalize_output(self, parsed: dict) -> dict:
        """Make sure all expected fields exist in the output."""
        defaults = {
            "personal_information": {
                "name": None,
                "email": None,
                "phone": None,
                "location": None,
                "linkedin": None,
            },
            "experience": [],
            "skills": [],
            "education": [],
            "projects": [],
        }

        for key, default_value in defaults.items():
            if key not in parsed or parsed[key] is None:
                parsed[key] = default_value

        return parsed
