from pydantic import BaseModel, Field
from typing import List, Optional


# --- Sub-models ---

class Education(BaseModel):
    """Schema for a single educational qualification."""
    degree: str
    institution: str
    specialization: Optional[str] = None
    cgpa: str


class Experience(BaseModel):
    """Schema for a single work experience entry."""
    company: str
    role: str
    duration: Optional[str] = None
    domain: str


# --- Main Output Model ---

class ResumeOutput(BaseModel):
    """The complete structured data extracted from the resume."""
    name: str
    roll_no: str
    email: str
    contact: str
    program: str
    education: List[Education]
    experience: List[Experience]

    # Matching-Specific Fields
    skills: List[str] = Field(description="List of 5-8 primary technical and business skills for case competitions.")
    certifications: List[str] = Field(description="List of relevant certifications or courses.")
    achievements: List[str] = Field(
        description="List of top 2-3 academic or professional achievements (e.g., Dean's List, Hackathon Winner).")
    interests: List[str] = Field(description="List of key interests (e.g., 'Investing', 'Running', 'Strategy').")

    # Critical for Matching Score (LLM's judgment is required here)
    leadership: bool = Field(
        description="True if the candidate has held significant leadership positions (e.g., President, Organizer, Core Committee).")
    reputation: float = Field(
        description="A derived score (1.0 to 5.0) based on overall profile strength and relevance to MBA/case competitions.")