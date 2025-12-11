# ============================================
# main.py
# ============================================
from utils import load_collections
from generator import generate_mini_questions
from retriever import retrieve_docs
from answer_generator import generate_sub_answer
from discriminator import synthesize_final_answer

if __name__ == "__main__":
    print("=" * 60)
    print("A/L Science GAN-RAG System")
    print("Subjects: Physics, Chemistry, Biology")
    print("=" * 60)
    
    print("\nLoading subject collections...")
    try:
        collections = load_collections()
        print(f"✅ Loaded {len(collections)} subject collections.")
    except Exception as e:
        print(f"❌ Error loading collections: {e}")
        exit(1)

    while True:
        user_question = input("\n📚 Enter your A/L Science question (or 'exit' to quit): ").strip()
        if user_question.lower() == 'exit':
            print("\n👋 Exiting A/L Science GAN-RAG. Good luck with your studies!")
            break
        
        if not user_question:
            print("⚠️  Please enter a valid question.")
            continue

        print("\n" + "=" * 60)
        print("🔍 STEP 1: Generating mini-questions...")
        print("=" * 60)
        mini_qs = generate_mini_questions(user_question)
        print(f"\n✅ Generated {len(mini_qs)} mini-questions:")
        for idx, mq in enumerate(mini_qs, 1):
            print(f"  {idx}. {mq}")

        print("\n" + "=" * 60)
        print("📖 STEP 2: Retrieving documents and generating sub-answers...")
        print("=" * 60)
        sub_answers = {}
        for idx, q in enumerate(mini_qs, 1):
            print(f"\n[{idx}/{len(mini_qs)}] Processing: {q}")
            docs = retrieve_docs(q, collections)
            print(f"  → Retrieved {len(docs)} relevant documents")
            sub_answer = generate_sub_answer(q, docs)
            sub_answers[q] = sub_answer
            print(f"  → Sub-answer preview: {sub_answer[:100]}...")

        print("\n" + "=" * 60)
        print("🎯 STEP 3: Synthesizing final answer...")
        print("=" * 60)
        final_answer = synthesize_final_answer(user_question, mini_qs, sub_answers)
        
        print("\n" + "=" * 60)
        print("✨ FINAL ANSWER:")
        print("=" * 60)
        print(final_answer)
        print("\n" + "=" * 60)