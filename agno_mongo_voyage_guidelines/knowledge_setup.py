from dotenv import load_dotenv
import os
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
print("VOYAGE_API_KEY:", os.getenv("VOYAGE_API_KEY"))
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase
from agno.vectordb.mongodb import MongoDb
from agno.embedder.voyageai import VoyageAIEmbedder

# Load environment variables (assume already loaded externally)
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "agno_launchpad")
MONGODB_VECTOR_COLLECTION_NAME = os.getenv("MONGODB_VECTOR_COLLECTION_NAME", "knowledge_vectors")
MONGODB_VECTOR_INDEX_NAME = os.getenv("MONGODB_VECTOR_INDEX_NAME", "vector_index")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-2")

# This script loads a sample PDF into the MongoDB vector store using Voyage AI embeddings
# You can replace the URL with your own PDF or data source
knowledge_base = PDFUrlKnowledgeBase(
    urls=["https://agno-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf"],
    vector_db=MongoDb(
        collection_name=MONGODB_VECTOR_COLLECTION_NAME,
        db_url=MONGODB_URI,
        db_name=MONGODB_DB_NAME,
        search_index_name=MONGODB_VECTOR_INDEX_NAME,
        embedder=VoyageAIEmbedder(id=VOYAGE_EMBEDDING_MODEL, api_key=VOYAGE_API_KEY),
    ),
)

if __name__ == "__main__":
    print("Loading knowledge base into MongoDB vector store (idempotent)...")
    # This will only add new data if it doesn't already exist
    knowledge_base.load(recreate=False)
    print("Knowledge base loaded!") 