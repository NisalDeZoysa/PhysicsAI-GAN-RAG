# ============================================
# answer_generator.py
# ============================================
from langchain_community.chat_models import ChatOpenAI
from langchain_core.prompts import PromptTemplate


def generate_sub_answer(question, docs):
    """Generate answer for a mini-question using retrieved documents"""
    if not docs:
        return "No relevant information found."
    
    llm = ChatOpenAI(temperature=0)
    prompt_template = """
You are an expert A/L Science tutor. Use the provided study materials to answer the question accurately and clearly. Focus on key concepts, definitions, and explanations suitable for A/L students.

Question: {question}

Study Materials:
{context}

Answer based solely on the materials provided. Include relevant examples or formulas if present. Keep it clear and educational.
"""
    
    # Format context from documents
    context_parts = []
    for doc in docs:
        source = doc['metadata'].get('source', 'Unknown')
        subject = doc['metadata'].get('subject', 'Unknown')
        unit = doc['metadata'].get('unit', 'Unknown')
        context_parts.append(f"[{subject} - {unit}] Source: {source}\n{doc['content']}")
    
    context_text = "\n---\n".join(context_parts)
    formatted = prompt_template.format(question=question, context=context_text)
    
    return llm.invoke(formatted).content