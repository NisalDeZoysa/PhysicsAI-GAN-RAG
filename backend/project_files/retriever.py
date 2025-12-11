
# ============================================
# retriever.py
# ============================================
def retrieve_docs(question, collections_dict, k=5):
    """Retrieve top-k relevant documents from all ChromaDB collections."""
    all_docs = []
    
    for subject_name, collection_data in collections_dict.items():
        collection = collection_data['collection']
        model = collection_data['model']
        
        # Generate embedding for the question
        query_embedding = model.encode([question], convert_to_numpy=True)[0]
        
        # Query the collection
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=k
        )
        
        # Convert results to document format
        if results['documents'] and results['documents'][0]:
            for i, doc_text in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                all_docs.append({
                    'content': doc_text,
                    'metadata': metadata,
                    'subject': subject_name
                })
    
    # Deduplicate documents by content
    seen = set()
    unique_docs = []
    for doc in all_docs:
        if doc['content'] not in seen:
            seen.add(doc['content'])
            unique_docs.append(doc)
    
    return unique_docs
