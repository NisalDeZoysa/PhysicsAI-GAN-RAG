# from fastapi import APIRouter, HTTPException
# from .schemas import MiniQuestionsRequest, AnswerRequest, AnswerResponse, SubAnswer
# from .services.rag_service import RAGService


# router = APIRouter()


# service = RAGService()


# @router.post("/mini_questions")
# async def mini_questions(req: MiniQuestionsRequest):
#     if not req.question.strip():
#         raise HTTPException(status_code=400, detail="Question required")
#     mini_qs = service.generate_mini_questions(req.question, num_mini=req.num_mini)
#     return {"mini_questions": mini_qs}


# @router.post("/answer", response_model=AnswerResponse)
# async def answer(req: AnswerRequest):
#     if not req.question.strip():
#         raise HTTPException(status_code=400, detail="Question required")


#     final_answer, sub_answers = service.full_answer_pipeline(req.question, num_mini=req.num_mini)


#     sub_list = [SubAnswer(mini_question=k, sub_answer=v) for k, v in sub_answers.items()]
#     return AnswerResponse(final_answer=final_answer, sub_answers=sub_list)

# backend/app/api.py
from fastapi import APIRouter, HTTPException
import logging
from services.rag_service import RAGService      # absolute import (services is sibling to app)
from .schemas import MiniQuestionsRequest, AnswerRequest  # relative import inside app package

logger = logging.getLogger("api")
router = APIRouter()

# create the service once (lazy init could be added if you want)
service = RAGService()

@router.get("/subjects")
async def list_subjects():
    return {"subjects": service.holder.list_subjects()}

@router.post("/answer")
async def answer(req: AnswerRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question required")
    logger.info(f"Received question: {req.question[:80]}...")
    final_answer, sub_answers = service.full_answer_pipeline(req.question, num_mini=req.num_mini)
    sub_list = [{"mini_question": k, "sub_answer": v} for k, v in sub_answers.items()]
    return {"final_answer": final_answer, "sub_answers": sub_list}
