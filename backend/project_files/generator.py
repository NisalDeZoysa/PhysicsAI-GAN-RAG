# ============================================
# generator.py
# ============================================
from langchain_community.chat_models import ChatOpenAI
from langchain_core.prompts import PromptTemplate


def generate_mini_questions(user_question, num_mini=7):
    """Generate mini-questions for A/L Science subjects"""
    llm = ChatOpenAI(temperature=0.5)
    prompt = PromptTemplate.from_template(
        """You are an A/L Science education expert. Given a student's question about Physics, Chemistry, or Biology, generate exactly {num} related mini-questions that cover additional concepts, definitions, examples, or context to help answer the main question comprehensively.

Main question: {question}

Output only the list of mini-questions, one per line, no numbering or extra text."""
    )
    chain = prompt | llm
    response = chain.invoke({"question": user_question, "num": num_mini}).content
    mini_questions = [q.strip() for q in response.split("\n") if q.strip()]
    return mini_questions[:num_mini]  # Ensure exactly num_mini
