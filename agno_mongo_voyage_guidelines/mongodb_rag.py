from dotenv import load_dotenv
import os
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# Log environment variables (without REMOVED_SECRETs)
logger.info(f"MONGODB_URI: {'*' * 10}...{'*' * 5}")  # Don't log the full URI
logger.info(f"VOYAGE_API_KEY: {'*' * 10}...")  # Don't log the API key

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase
from agno.vectordb.mongodb import MongoDb
from agno.embedder.voyageai import VoyageAIEmbedder
from agno.storage.mongodb import MongoDbStorage
from agno.document.base import Document

# Environment variables
MONGODB_URI = os.getenv("MONGODB_URI")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-2")

# Create the knowledge base with MongoDB vector store
def create_knowledge_base():
    logger.info("Creating knowledge base with MongoDB vector store")
    try:
        kb = PDFUrlKnowledgeBase(
            urls=["https://agno-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf"],
            vector_db=MongoDb(
                collection_name="knowledge_vectors",
                db_url=MONGODB_URI,
                search_index_name="vector_index",
                embedder=VoyageAIEmbedder(
                    id=VOYAGE_EMBEDDING_MODEL, 
                    api_key=VOYAGE_API_KEY,
                    dimensions=1024
                ),
            ),
        )
        logger.info("Knowledge base created successfully")
        return kb
    except Exception as e:
        logger.error(f"Error creating knowledge base: {e}")
        raise

# Create a RAG agent with MongoDB storage
def create_rag_agent(knowledge_base):
    logger.info("Creating RAG agent with MongoDB storage")
    try:
        agent = Agent(
            name="MongoDB RAG Agent",
            agent_id="mongodb_rag_agent",
            model=OpenAIChat(id="gpt-4o-mini"),
            knowledge=knowledge_base,
            storage=MongoDbStorage(
                collection_name="rag_agent_sessions", 
                db_url=MONGODB_URI
            ),
            add_history_to_messages=True,
            search_knowledge=True,
            markdown=True,
            show_tool_calls=True,
            instructions=[
                "You are a knowledgeable assistant that answers questions about Thai cuisine.",
                "Always cite the page number or source when you answer from the knowledge base.",
            ],
        )
        logger.info("RAG agent created successfully")
        return agent
    except Exception as e:
        logger.error(f"Error creating RAG agent: {e}")
        raise

if __name__ == "__main__":
    try:
        # Create knowledge base
        kb = create_knowledge_base()
        
        # Load the knowledge base
        logger.info("Loading knowledge base (this may take a moment)...")
        kb.load(recreate=False)
        logger.info("Knowledge base loaded successfully")
        
        # Create and use the agent
        agent = create_rag_agent(kb)
        
        # Sample chat interaction
        logger.info("Starting chat with agent")
        agent.print_response("Tell me about Tom Yum soup and how to make it", stream=True)
        
    except Exception as e:
        logger.error(f"An error occurred: {e}") 