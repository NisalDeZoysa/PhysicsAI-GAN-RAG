# ============================================
# discriminator.py
# ============================================
from langchain_community.chat_models import ChatOpenAI
from langchain_core.prompts import PromptTemplate


def synthesize_final_answer(original_question, mini_questions, sub_answers):
    """Synthesize final answer from sub-answers"""
    llm = ChatOpenAI(temperature=0)
    
    context = ""
    for mq in mini_questions:
        context += f"Mini-question: {mq}\nSub-answer: {sub_answers[mq]}\n\n"
    
    prompt = PromptTemplate.from_template(
        """You are an expert A/L Science educator and discriminator. Evaluate the sub-answers to mini-questions, extract only relevant and accurate information for the original question, discard irrelevant or redundant parts, and synthesize a clear, comprehensive final answer suitable for an A/L student.

Use clear explanations, include relevant formulas or examples where appropriate, and maintain an educational tone.

Original Question: {question}

Sub-answers from mini-questions:
{context}

Final Synthesized Answer:
"""
    )
    
    chain = prompt | llm
    answer = chain.invoke({"question": original_question, "context": context}).content
    return answer

