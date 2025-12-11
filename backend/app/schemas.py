from pydantic import BaseModel
from typing import List, Optional


class MiniQuestionsRequest(BaseModel):
    question: str
    num_mini: Optional[int] = 7
    


class AnswerRequest(BaseModel):
    question: str
    num_mini: Optional[int] = 7
    


class SubAnswer(BaseModel):
    mini_question: str
    sub_answer: str
    


class AnswerResponse(BaseModel):
    final_answer: str
    sub_answers: List[SubAnswer]