from dotenv import load_dotenv
import os
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.storage.mongodb import MongoDbStorage
from agno.vectordb.mongodb import MongoDb
from agno.embedder.voyageai import VoyageAIEmbedder
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase

# Load environment variables (assume already loaded externally)
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "agno_launchpad")
MONGODB_VECTOR_COLLECTION_NAME = os.getenv("MONGODB_VECTOR_COLLECTION_NAME", "knowledge_vectors")
MONGODB_VECTOR_INDEX_NAME = os.getenv("MONGODB_VECTOR_INDEX_NAME", "vector_index")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-2")

# Load the knowledge base (same as in playground.py)
knowledge_base = PDFUrlKnowledgeBase(
    urls=["https://agno-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf"],
    vector_db=MongoDb(
        collection_name=MONGODB_VECTOR_COLLECTION_NAME,
        db_url=MONGODB_URI,
        db_name=MONGODB_DB_NAME,
        search_index_name=MONGODB_VECTOR_INDEX_NAME,
        embedder=VoyageAIEmbedder(api_key=VOYAGE_API_KEY, model=VOYAGE_EMBEDDING_MODEL),
    ),
)

# Define the agent
agent = Agent(
    name="MongoDB + Voyage AI Agent",
    model=OpenAIChat(id="gpt-4o"),
    knowledge=knowledge_base,
    storage=MongoDbStorage(collection_name="agent_sessions", db_url=MONGODB_URI, db_name=MONGODB_DB_NAME),
    add_history_to_messages=True,
    markdown=True,
)

if __name__ == "__main__":
    print("Welcome to the MongoDB + Voyage AI Agent CLI!")
    print("Type your question and press Enter (Ctrl+C to exit).\n")
    while True:
        try:
            user_input = input("You: ")
            response = agent.print_response(user_input, markdown=True)
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break 