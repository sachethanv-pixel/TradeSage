import os
import vertexai
from vertexai.language_models import TextEmbeddingModel
from app.services.google_sheets_service import get_sheets_service
from typing import List, Dict, Any
import numpy as np

class SheetsRAGService:
    def __init__(self):
        self.project_id = os.getenv("PROJECT_ID")
        self.region = os.getenv("REGION", "us-central1")
        self.embedding_model = None
        self._initialized = False

    def _init_vertex(self):
        if self._initialized:
            return True
        try:
            if self.project_id:
                vertexai.init(project=self.project_id, location=self.region)
                self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
                self._initialized = True
                return True
            return False
        except Exception as e:
            print(f"⚠️ Vertex AI initialization failed in SheetsRAGService: {e}")
            return False

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        if not self._init_vertex() or not self.embedding_model:
            return []
        try:
            embeddings = self.embedding_model.get_embeddings(texts)
            return [emb.values for emb in embeddings]
        except Exception as e:
            print(f"❌ Error getting embeddings: {e}")
            return []

    def cosine_similarity(self, a, b):
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    async def search_news_from_sheets(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search news articles stored in Google Sheets using RAG."""
        sheets_service = get_sheets_service()
        articles = sheets_service.get_news_data()

        if not articles:
            return []

        if not self._init_vertex() or not self.embedding_model:
            # Fallback to simple keyword search if Vertex AI is not available
            results = [a for a in articles if query.lower() in a.get('Title', '').lower() or query.lower() in a.get('Summary', '').lower()]
            return results[:limit]

        try:
            # 1. Get query embedding
            query_embedding = self.get_embeddings([query])[0]

            # 2. Get embeddings for articles (In a real app, these should be cached/pre-computed)
            # For demonstration, we'll embed the top 20 most recent articles from the sheet
            recent_articles = articles[-20:] if len(articles) > 20 else articles
            article_texts = [f"{a.get('Title', '')} {a.get('Summary', '')}" for a in recent_articles]
            article_embeddings = self.get_embeddings(article_texts)

            if not article_embeddings:
                return []

            # 3. Calculate similarities
            scored_articles = []
            for i, emb in enumerate(article_embeddings):
                score = self.cosine_similarity(query_embedding, emb)
                scored_articles.append({
                    "article": recent_articles[i],
                    "score": float(score)
                })

            # 4. Sort and return top results
            scored_articles.sort(key=lambda x: x['score'], reverse=True)

            results = []
            for item in scored_articles[:limit]:
                article = item['article']
                results.append({
                    "title": article.get('Title', ''),
                    "summary": article.get('Summary', ''),
                    "source": article.get('Source', ''),
                    "url": article.get('URL', ''),
                    "date": article.get('Published', ''),
                    "relevance_score": item['score'],
                    "data_source": "google_sheets_rag"
                })

            return results
        except Exception as e:
            print(f"❌ Sheets RAG search failed: {e}")
            return []

# Singleton instance
_sheets_rag_service = None

def get_sheets_rag_service() -> SheetsRAGService:
    global _sheets_rag_service
    if _sheets_rag_service is None:
        _sheets_rag_service = SheetsRAGService()
    return _sheets_rag_service
