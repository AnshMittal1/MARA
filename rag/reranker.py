from sentence_transformers import CrossEncoder

class Reranker:
    def __init__(self, model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model = CrossEncoder(model_name)
        
    def rerank(self, query: str, docs: list, top_k: int = 5) -> list:
        if not docs:
            return []
            
        pairs = [[query, doc.page_content] for doc in docs]
        scores = self.model.predict(pairs)
        
        scored_docs = list(zip(scores, docs))
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        
        return [doc for score, doc in scored_docs[:top_k]]
