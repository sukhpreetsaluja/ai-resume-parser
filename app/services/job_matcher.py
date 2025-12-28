import numpy as np
from app.services.embedding_service import EmbeddingService


HARDCODED_JOBS = [
    {
        "id": "job-001",
        "title": "Python Backend Developer",
        "company": "TechCorp Solutions",
        "location": "Remote",
        "description": "We're looking for a Python Backend Developer with experience in Flask, FastAPI, REST APIs, PostgreSQL, and cloud deployment. Must have strong problem-solving skills and experience with Docker and CI/CD pipelines.",
        "required_skills": ["Python", "Flask", "FastAPI", "PostgreSQL", "Docker", "Git", "REST API"],
    },
    {
        "id": "job-002",
        "title": "Digital Marketing Manager",
        "company": "BrandBoost Media",
        "location": "Mumbai, India",
        "description": "Seeking a creative Digital Marketing Manager to lead our online campaigns. Experience with SEO, SEM, social media marketing, content strategy, Google Analytics, and email marketing automation required. Strong communication and data analysis skills essential.",
        "required_skills": ["SEO", "SEM", "Social Media Marketing", "Google Analytics", "Content Strategy", "Email Marketing", "Communication"],
    },
    {
        "id": "job-003",
        "title": "Financial Analyst",
        "company": "Wealth Management Partners",
        "location": "Delhi NCR",
        "description": "Looking for a detail-oriented Financial Analyst to analyze market trends, prepare financial reports, and support investment decisions. Strong Excel, financial modeling, and data analysis skills required. CFA or MBA preferred.",
        "required_skills": ["Financial Modeling", "Excel", "Data Analysis", "Reporting", "Investment Analysis", "Market Research"],
    },
    {
        "id": "job-004",
        "title": "Content Writer & Video Editor",
        "company": "Creative Studios India",
        "location": "Bangalore, India",
        "description": "We need a creative Content Writer and Video Editor who can produce engaging written content and edit high-quality videos. Experience with Adobe Premiere Pro, After Effects, social media content creation, and storytelling required. YouTube channel experience is a plus.",
        "required_skills": ["Content Writing", "Video Editing", "Adobe Premiere Pro", "After Effects", "YouTube", "Storytelling", "Social Media"],
    },
    {
        "id": "job-005",
        "title": "System Administrator",
        "company": "Enterprise IT Services",
        "location": "Hybrid - Ludhiana",
        "description": "Seeking a System Administrator with strong Linux administration skills, virtualization (Proxmox/VMware), networking, backup solutions, and automation scripting. Experience managing mail servers and self-hosted infrastructure is a plus.",
        "required_skills": ["Linux", "Proxmox", "VMware", "Networking", "Bash", "Python", "Backup Solutions", "Mail Server"],
    },
    {
        "id": "job-006",
        "title": "Sales Executive - IT Services",
        "company": "Pioneer Tech Solutions",
        "location": "Ludhiana, India",
        "description": "Looking for an energetic Sales Executive to drive B2B sales of IT services and solutions. Must have excellent communication, client relationship management, and technical understanding of IT products. Experience in financial services or enterprise sales preferred.",
        "required_skills": ["B2B Sales", "Client Relationship Management", "Communication", "IT Services", "Negotiation", "Presentation"],
    },
    {
        "id": "job-007",
        "title": "Project Manager - Education Technology",
        "company": "EduLearn India",
        "location": "Remote",
        "description": "Seeking a Project Manager to oversee educational technology initiatives. Experience with curriculum development, student engagement, educational platforms, and project coordination required. Background in computer science education is highly valued.",
        "required_skills": ["Project Management", "Education Technology", "Curriculum Development", "Student Engagement", "Communication", "Planning"],
    },
    {
        "id": "job-008",
        "title": "DevOps Engineer",
        "company": "CloudScale Systems",
        "location": "Hybrid - Chandigarh",
        "description": "Looking for a DevOps Engineer with expertise in infrastructure automation, containerization (Docker/Kubernetes), CI/CD pipelines, monitoring, and cloud platforms. Experience with Proxmox or virtualization is highly valued.",
        "required_skills": ["Docker", "Kubernetes", "Jenkins", "Terraform", "AWS", "Linux", "Python", "Monitoring"],
    }
]


class JobMatcher:
    """Matches resumes to jobs using vector similarity."""

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self._job_embeddings = None

    def _get_job_embeddings(self) -> dict[str, list[float]]:
        """Get or generate embeddings for all jobs."""
        if self._job_embeddings is None:
            self._job_embeddings = {}
            for job in HARDCODED_JOBS:
                # Combine title, description, and skills for embedding
                job_text = f"{job['title']}. {job['description']} Required skills: {', '.join(job['required_skills'])}"
                embedding = self.embedding_service.generate_embedding(job_text)
                self._job_embeddings[job['id']] = embedding

        return self._job_embeddings

    @staticmethod
    def cosine_similarity(vec1: list[float], vec2: list[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)

        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    def match_resume_to_jobs(self, resume_embedding: list[float], top_k: int = 8) -> list[dict]:
        """
        Find the best matching jobs for a resume.

        Args:
            resume_embedding: Vector embedding of the resume
            top_k: Number of top matches to return

        Returns:
            List of jobs with similarity scores, sorted by relevance
        """
        job_embeddings = self._get_job_embeddings()
        matches = []

        for job in HARDCODED_JOBS:
            job_embedding = job_embeddings[job['id']]
            similarity = self.cosine_similarity(resume_embedding, job_embedding)

            # Convert similarity to percentage (0-100)
            match_percentage = round(similarity * 100, 2)

            matches.append({
                "job_id": job['id'],
                "title": job['title'],
                "company": job['company'],
                "location": job['location'],
                "description": job['description'],
                "required_skills": job['required_skills'],
                "match_score": match_percentage,
            })

        # Sort by match score descending
        matches.sort(key=lambda x: x['match_score'], reverse=True)

        return matches[:top_k]
