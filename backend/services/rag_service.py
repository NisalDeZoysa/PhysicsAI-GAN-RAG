# This file glues your existing modules into a callable service
from typing import Dict, List, Tuple
from project_files.generator import generate_mini_questions
from project_files.retriever import retrieve_docs
from project_files.answer_generator import generate_sub_answer
from project_files.discriminator import synthesize_final_answer
from project_files.utils import load_collections


class RAGService:
    def __init__(self):
        # Load chroma collections and keep them in memory
        self.collections = load_collections()


    def generate_mini_questions(self, question: str, num_mini: int = 7) -> List[str]:
        return generate_mini_questions(question, num_mini=num_mini)
            


    def full_answer_pipeline(self, question: str, num_mini: int = 7) -> Tuple[str, Dict[str,str]]:
        mini_qs = self.generate_mini_questions(question, num_mini=num_mini)
        sub_answers = {}
        for mq in mini_qs:
            docs = retrieve_docs(mq, self.collections)
            sub = generate_sub_answer(mq, docs)
            sub_answers[mq] = sub
        final_answer = synthesize_final_answer(question, mini_qs, sub_answers)
        return final_answer, sub_answers