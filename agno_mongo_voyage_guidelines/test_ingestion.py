import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file in the same directory
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from agno.vectordb.mongodb import MongoDb
from agno.embedder.voyageai import VoyageAIEmbedder
from agno.knowledge.combined import CombinedKnowledgeBase
from agno.knowledge.text import TextKnowledgeBase # For the source
from agno.document.reader.text_reader import TextReader # To read the test file

# --- Configuration (mirroring playground.py) ---
UPLOAD_DIR = Path("uploaded_files") # Although not directly used for source path here
TEST_FILE_PATH = Path("test_upload.txt") # The file we just created

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "agno_launchpad")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-2")

COMBINED_KB_COLLECTION = "file_upload_combined_vectors"
COMBINED_KB_INDEX = "file_upload_combined_index"
TEXT_KB_COLLECTION = "file_upload_text_vectors" # Source KB collection
TEXT_KB_INDEX = "file_upload_text_index" # Source KB index

async def run_test():
    print("--- Starting Ingestion Test ---")
    if not MONGODB_URI or not VOYAGE_API_KEY:
        print("Error: MONGODB_URI or VOYAGE_API_KEY not found in environment variables.")
        return

    print(f"Using MongoDB: {MONGODB_DB_NAME}/{COMBINED_KB_COLLECTION}")
    print(f"Using Voyage Model: {VOYAGE_EMBEDDING_MODEL}")
    print(f"Test file path: {TEST_FILE_PATH.resolve()}")

    try:
        # Initialize Embedder
        print("Initializing VoyageAIEmbedder...")
        embedder = VoyageAIEmbedder(id=VOYAGE_EMBEDDING_MODEL, api_key=VOYAGE_API_KEY)
        print("Embedder initialized.")

        # Initialize Vector DB for CombinedKB
        print("Initializing MongoDb for CombinedKB...")
        combined_vector_db = MongoDb(
            collection_name=COMBINED_KB_COLLECTION,
            db_url=MONGODB_URI,
            db_name=MONGODB_DB_NAME,
            search_index_name=COMBINED_KB_INDEX,
            embedder=embedder, # Use the same embedder instance
        )
        print("CombinedKB Vector DB initialized.")

        # Initialize the TextKnowledgeBase Source (using its own collection for structure, though combined_kb manages the final storage)
        print("Initializing TextKnowledgeBase Source...")
        text_kb_source = TextKnowledgeBase(
            # path=str(UPLOAD_DIR), # Not needed when loading specific docs
            vector_db=MongoDb( # Technically needs a vector_db, even if not the primary one
                collection_name=TEXT_KB_COLLECTION,
                db_url=MONGODB_URI,
                db_name=MONGODB_DB_NAME,
                search_index_name=TEXT_KB_INDEX,
                embedder=embedder,
            ),
        )
        print("TextKnowledgeBase Source initialized.")

        # Initialize CombinedKnowledgeBase
        print("Initializing CombinedKnowledgeBase...")
        combined_kb = CombinedKnowledgeBase(
            sources=[text_kb_source], # Include the source type
            vector_db=combined_vector_db, # The main vector DB target
        )
        print("CombinedKnowledgeBase initialized.")

        # Read the test document using TextReader
        print(f"Reading test file: {TEST_FILE_PATH}...")
        reader = TextReader()
        documents_to_load = reader.read(str(TEST_FILE_PATH))
        if not documents_to_load:
             print("Error: TextReader failed to read the test file.")
             return
        print(f"Read {len(documents_to_load)} document(s) from test file.")
        print(f"Document content: {documents_to_load[0].content}")

        # Attempt to load documents into CombinedKB
        print("Attempting combined_kb.aload_documents...")
        await combined_kb.aload_documents(documents_to_load, upsert=True)
        print("--- SUCCESS: aload_documents completed without error! ---")

    except Exception as e:
        print(f"--- FAILURE: An error occurred during the test ---")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_test()) 