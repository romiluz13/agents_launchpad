from dotenv import load_dotenv
import os
from pathlib import Path
import logging
import shutil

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
from agno.knowledge.combined import CombinedKnowledgeBase
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.knowledge.csv import CSVKnowledgeBase
from agno.knowledge.docx import DocxKnowledgeBase
from agno.knowledge.json import JSONKnowledgeBase
from agno.knowledge.text import TextKnowledgeBase
from agno.vectordb.mongodb import MongoDb
from agno.embedder.voyageai import VoyageAIEmbedder
from agno.storage.mongodb import MongoDbStorage
from agno.document.base import Document
from agno.document.reader.pdf_reader import PDFReader
from agno.document.reader.csv_reader import CSVReader
from agno.document.reader.docx_reader import DocxReader
from agno.document.reader.json_reader import JSONReader
from agno.document.reader.text_reader import TextReader
import traceback # Add traceback for detailed error logging

# Environment variables
MONGODB_URI = os.getenv("MONGODB_URI")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-2")

# Create upload directory
UPLOAD_DIR = Path("uploaded_files")
UPLOAD_DIR.mkdir(exist_ok=True)

# Create an embedder instance to reuse
def create_embedder():
    logger.info(f"Creating VoyageAI embedder with model: {VOYAGE_EMBEDDING_MODEL}")
    return VoyageAIEmbedder(
        id=VOYAGE_EMBEDDING_MODEL,
        api_key=VOYAGE_API_KEY,
        dimensions=1024  # Explicitly set dimensions
    )

# Create knowledge base for each file type
def create_file_knowledge_bases():
    logger.info("Creating knowledge bases for different file types")
    embedder = create_embedder()
    
    # PDF Knowledge Base
    pdf_kb = PDFKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_pdf_vectors",
            db_url=MONGODB_URI,
            search_index_name="file_upload_pdf_index",
            embedder=embedder,
        ),
    )
    
    # CSV Knowledge Base
    csv_kb = CSVKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_csv_vectors",
            db_url=MONGODB_URI,
            search_index_name="file_upload_csv_index",
            embedder=embedder,
        ),
    )
    
    # DOCX Knowledge Base
    docx_kb = DocxKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_docx_vectors",
            db_url=MONGODB_URI,
            search_index_name="file_upload_docx_index",
            embedder=embedder,
        ),
    )
    
    # JSON Knowledge Base
    json_kb = JSONKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_json_vectors",
            db_url=MONGODB_URI,
            search_index_name="file_upload_json_index",
            embedder=embedder,
        ),
    )
    
    # Text Knowledge Base
    text_kb = TextKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_text_vectors",
            db_url=MONGODB_URI,
            search_index_name="file_upload_text_index",
            embedder=embedder,
        ),
    )
    
    # Combined Knowledge Base
    combined_kb = CombinedKnowledgeBase(
        sources=[pdf_kb, csv_kb, docx_kb, json_kb, text_kb],
        vector_db=MongoDb(
            collection_name="file_upload_combined_vectors",
            db_url=MONGODB_URI,
            search_index_name="file_upload_combined_index",
            embedder=embedder,
        ),
    )
    
    logger.info("Knowledge bases created successfully")
    return {
        "pdf": pdf_kb,
        "csv": csv_kb,
        "docx": docx_kb,
        "json": json_kb,
        "text": text_kb,
        "combined": combined_kb
    }

# Create file upload agent
def create_file_upload_agent(combined_kb):
    logger.info("Creating file upload agent")
    try:
        agent = Agent(
            name="File Upload Agent 📁",
            agent_id="file_uploader_agent_001",
            model=OpenAIChat(id="gpt-4o-mini"),
            knowledge=combined_kb,
            storage=MongoDbStorage(
                collection_name="file_upload_agent_sessions",
                db_url=MONGODB_URI
            ),
            add_history_to_messages=True,
            search_knowledge=True,
            markdown=True,
            show_tool_calls=True,
            instructions=[
                "You are a file upload and knowledge ingestion expert.",
                "Answer questions about uploaded files (PDF, CSV, DOCX, JSON, TXT).",
                "Always cite the file name and type in your answers.",
            ],
        )
        logger.info("File upload agent created successfully")
        return agent
    except Exception as e:
        logger.error(f"Error creating file upload agent: {e}")
        raise

# Process file upload - manually create Document for text files
def process_file_upload(file_path, kb_dict):
    try:
        logger.info(f"Processing uploaded file: {file_path}")
        file_name = os.path.basename(file_path)
        file_ext = file_name.split('.')[-1].lower()

        # Log kb_dict status before use
        if kb_dict is None:
            logger.error("kb_dict is None before processing!")
            return False, "Internal server error: Knowledge base dictionary not initialized."
        else:
            # Use list() to avoid potential issues if keys change during logging
            logger.info(f"kb_dict keys before processing: {list(kb_dict.keys())}")


        # For text files, directly create a Document object
        if file_ext in ['txt', 'text']:
            try:
                logger.info(f"Reading text file: {file_path}")
                with open(file_path, 'r') as f:
                    content = f.read()
                # Create Document object manually
                documents = [Document(content=content, name=file_name)]
                logger.info("Accessing kb_dict['text']") # Log before access
                kb = kb_dict["text"]
                kb_type = "TEXT"
                logger.info(f"Created Document object from text file: {file_name}")
            except KeyError:
                logger.error("Key 'text' not found in kb_dict!")
                return False, "Internal server error: Text knowledge base not found."
            except Exception as e:
                logger.error(f"Error reading text file: {e}")
                return False, f"Error reading text file: {str(e)}"
        else:
            # Select the appropriate reader based on file extension
            kb = None # Initialize kb to None
            reader = None # Initialize reader to None
            kb_type = None # Initialize kb_type to None

            try: # Wrap kb_dict access in try-except for KeyError
                if file_ext == 'pdf':
                    reader = PDFReader()
                    logger.info("Accessing kb_dict['pdf']") # Log before access
                    kb = kb_dict["pdf"]
                    kb_type = "PDF"
                elif file_ext == 'csv':
                    reader = CSVReader()
                    logger.info("Accessing kb_dict['csv']") # Log before access
                    kb = kb_dict["csv"]
                    kb_type = "CSV"
                elif file_ext == 'docx':
                    reader = DocxReader()
                    logger.info("Accessing kb_dict['docx']") # Log before access
                    kb = kb_dict["docx"]
                    kb_type = "DOCX"
                elif file_ext == 'json':
                    reader = JSONReader()
                    logger.info("Accessing kb_dict['json']") # Log before access
                    kb = kb_dict["json"]
                    kb_type = "JSON"
                else:
                    logger.error(f"Unsupported file type: {file_ext}")
                    return False, f"Unsupported file type: {file_ext}"
            except KeyError as e:
                 logger.error(f"Key '{e}' not found in kb_dict for file extension '{file_ext}'!")
                 return False, f"Internal server error: Knowledge base for '{file_ext}' not found."


            # Check if kb was assigned (should be redundant due to the else above, but safe)
            if kb is None or reader is None:
                 logger.error(f"Failed to assign reader or kb for extension: {file_ext}")
                 return False, f"Internal error handling file type: {file_ext}"

            logger.info(f"Reading file with {reader.__class__.__name__}")
            documents = reader.read(str(file_path))

        if not documents:
            logger.error(f"No documents extracted from {file_name}")
            return False, f"Failed to extract content from {file_name}"

        logger.info(f"Extracted {len(documents)} document chunks from {file_name}")

        # Load documents into the specific knowledge base
        if kb is None:
             logger.error("kb is None before loading documents!")
             return False, "Internal server error: Knowledge base not selected."
        logger.info(f"Loading documents into {kb.__class__.__name__}")
        kb.load_documents(documents, upsert=True)

        # Also load into combined knowledge base for unified search
        logger.info("Accessing kb_dict['combined']") # Log before access
        kb_dict["combined"].load_documents(documents, upsert=True)

        logger.info(f"Successfully processed {file_name}")
        return True, f"Successfully ingested {file_name}"

    except KeyError as e:
        logger.error(f"KeyError accessing kb_dict: {e}")
        logger.error(traceback.format_exc())
        return False, f"Internal server error: Missing knowledge base key '{e}'."
    except TypeError as e:
        if "'NoneType' object is not subscriptable" in str(e):
            logger.error(f"Caught TypeError (NoneType subscriptable): {e}")
            logger.error("This likely means kb_dict itself or a required sub-component was None.")
            logger.error(traceback.format_exc())
            # Check kb_dict again just in case
            logger.error(f"Value of kb_dict at time of error: {kb_dict}")
            return False, f"Internal server error: {str(e)}"
        else:
            # Re-raise other TypeErrors
            logger.error(f"Caught unexpected TypeError: {e}")
            logger.error(traceback.format_exc())
            return False, f"Internal server error: {str(e)}"
    except Exception as e:
        logger.error(f"Generic error processing file: {e}")
        logger.error(traceback.format_exc())
        return False, f"Error processing file: {str(e)}"


if __name__ == "__main__":
    try:
        # Create knowledge bases
        kb_dict = create_file_knowledge_bases()
        
        # Create file upload agent
        agent = create_file_upload_agent(kb_dict["combined"])
        
        # Test with a sample file
        test_file = UPLOAD_DIR / "test_upload.txt"
        with open(test_file, "w") as f:
            f.write("This is a test document for the file upload agent.")
        
        # Process the test file
        success, message = process_file_upload(test_file, kb_dict)
        logger.info(f"Test upload result: {message}")
        
        if success:
            # Try a query against the uploaded content
            logger.info("Testing query against uploaded content")
            agent.print_response("What does the test document say?", stream=True)
        
    except Exception as e:
        logger.error(f"An error occurred: {e}")
