from pydantic import BaseModel

class UserFeedback(BaseModel):
    question: str
    system_answer: str
    is_correct: bool
    corrected_solution: str | None = None