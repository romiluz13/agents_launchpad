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

# --- DEBUG: Print loaded MONGODB_URI ---
loaded_uri = os.getenv("MONGODB_URI")
logger.info(f"DEBUG: Loaded MONGODB_URI = {loaded_uri}")
if not loaded_uri or "/agno_launchpad?" not in loaded_uri:
    logger.warning("DEBUG: MONGODB_URI does not seem to contain '/agno_launchpad?'")

DB_NAME = os.getenv("MONGODB_DB_NAME", "agno")
logger.info(f"DEBUG: Loaded MONGODB_DB_NAME = {DB_NAME}")
# --- END DEBUG ---

# Import required modules
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.playground import Playground, serve_playground_app
from agno.storage.mongodb import MongoDbStorage
from agno.vectordb.mongodb import MongoDb
from agno.embedder.voyageai import VoyageAIEmbedder
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.yfinance import YFinanceTools
from pymongo import MongoClient # Import MongoClient

# File upload imports
from fastapi import UploadFile, File, APIRouter, Form
from fastapi.responses import JSONResponse
from agno.knowledge.combined import CombinedKnowledgeBase
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.knowledge.csv import CSVKnowledgeBase
from agno.knowledge.docx import DocxKnowledgeBase
from agno.knowledge.json import JSONKnowledgeBase
from agno.knowledge.text import TextKnowledgeBase
from agno.document.base import Document
from agno.document.reader.pdf_reader import PDFReader
from agno.document.reader.csv_reader import CSVReader
from agno.document.reader.docx_reader import DocxReader
from agno.document.reader.json_reader import JSONReader
from agno.document.reader.text_reader import TextReader

# Optional tools if available
try:
    from agno.tools.dalle import DalleTools
    dalle_available = True
except ImportError:
    DalleTools = None
    dalle_available = False

try:
    from agno.tools.youtube import YouTubeTools
    youtube_available = True
except ImportError:
    YouTubeTools = None
    youtube_available = False

# Environment variables
MONGODB_URI = os.getenv("MONGODB_URI")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-2")

# Dimensions for VoyageAI embedder
VOYAGE_DIMENSIONS = 1024

# Create a single MongoDB client instance
logger.info(f"Creating MongoDB client for URI: {'*' * 10}...{'*' * 5}")
try:
    mongo_client = MongoClient(MONGODB_URI)
    # The ismaster command is cheap and does not require auth.
    mongo_client.admin.command('ismaster')
    logger.info("MongoDB client created and connection verified.")
except Exception as e:
    logger.error(f"Failed to create MongoDB client or verify connection: {e}")
    mongo_client = None # Set client to None if connection fails

if mongo_client is None:
    print("Error: Could not connect to MongoDB. Please check the MONGODB_URI environment variable and ensure that the MongoDB server is running.")
    exit(1)

# Create upload directory
UPLOAD_DIR = Path("uploaded_files")
UPLOAD_DIR.mkdir(exist_ok=True)

# Create embedder to reuse across knowledge bases
embedder = VoyageAIEmbedder(
    id=VOYAGE_EMBEDDING_MODEL,
    api_key=VOYAGE_API_KEY,
    dimensions=VOYAGE_DIMENSIONS
)

# === SHARED KNOWLEDGE BASE (PDF RAG) ===
if mongo_client is not None:
    try:
        knowledge_base = PDFUrlKnowledgeBase(
            urls=["https://agno-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf"],
            vector_db=MongoDb(
                collection_name="knowledge_vectors",
                db_url=MONGODB_URI,
                database=DB_NAME,
                search_index_name="vector_index",
                embedder=embedder,
            )
        )
    except Exception as e:
        logger.error(f"Failed to initialize knowledge_base: {e}")
        knowledge_base = None

    # === FILE UPLOAD KNOWLEDGE BASES ===
    pdf_kb = PDFKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_pdf_vectors",
            db_url=MONGODB_URI,
            database=DB_NAME,
            search_index_name="file_upload_pdf_index",
            embedder=embedder,
        ),
    )

    csv_kb = CSVKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_csv_vectors",
            db_url=MONGODB_URI,
            database=DB_NAME,
            search_index_name="file_upload_csv_index",
            embedder=embedder,
        ),
    )

    docx_kb = DocxKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_docx_vectors",
            db_url=MONGODB_URI,
            database=DB_NAME,
            search_index_name="file_upload_docx_index",
            embedder=embedder,
        ),
    )

    json_kb = JSONKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_json_vectors",
            db_url=MONGODB_URI,
            database=DB_NAME,
            search_index_name="file_upload_json_index",
            embedder=embedder,
        ),
    )

    text_kb = TextKnowledgeBase(
        path=str(UPLOAD_DIR),
        vector_db=MongoDb(
            collection_name="file_upload_text_vectors",
            db_url=MONGODB_URI,
            database=DB_NAME,
            search_index_name="file_upload_text_index",
            embedder=embedder,
        ),
    )

    combined_kb = CombinedKnowledgeBase(
        sources=[pdf_kb, csv_kb, docx_kb, json_kb, text_kb],
        vector_db=MongoDb(
            collection_name="file_upload_combined_vectors",
            db_url=MONGODB_URI,
            database=DB_NAME,
            search_index_name="file_upload_combined_index",
            embedder=embedder,
        ),
    )

# === AGENTS DEFINITIONS ===

# Web Agent - Real-time web search
web_agent = Agent(
    name="Web Agent 🌐",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[DuckDuckGoTools()],
    storage=MongoDbStorage(
        collection_name="web_agent_sessions",
        db_url=MONGODB_URI # Correct: Uses URI
    ),
    add_history_to_messages=True,
    markdown=True,
    show_tool_calls=True,
    instructions=[
        "You are an experienced web researcher and news analyst!",
        "Always include sources in your answers.",
    ],
)

# Finance Agent - Market data, stocks, news
finance_agent = Agent(
    name="Finance Agent 💹",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[YFinanceTools(stock_price=True, analyst_recommendations=True, company_info=True, company_news=True)],
    storage=MongoDbStorage(
        collection_name="finance_agent_sessions",
        db_url=MONGODB_URI # Correct: Uses URI
    ),
    add_history_to_messages=True,
    markdown=True,
    show_tool_calls=True,
    instructions=[
        "You are a skilled financial analyst with expertise in market data!",
        "Always use tables to display data.",
    ],
)

# Knowledge Agent - Deep RAG, PDF Q&A from shared knowledge
knowledge_agent = Agent(
    name="Knowledge Agent 📚",
    agent_id="knowledge_agent_pdf_001",
    model=OpenAIChat(id="gpt-4o-mini"),
    knowledge=knowledge_base,
    storage=MongoDbStorage(
        collection_name="knowledge_agent_sessions",
        db_url=MONGODB_URI # Correct: Uses URI
    ),
    add_history_to_messages=True,
    search_knowledge=True,
    markdown=True,
    show_tool_calls=True,
    instructions=[
        "You are a world-class expert in Thai cuisine and culinary history.",
        "Always cite the source or page number when answering from the knowledge base.",
    ],
)

# File Upload Agent
file_upload_agent = Agent(
    name="File Upload Agent 📁",
    agent_id="file_uploader_agent_001",
    model=OpenAIChat(id="gpt-4o-mini"),
    knowledge=combined_kb,
    storage=MongoDbStorage(
        collection_name="file_upload_agent_sessions",
        db_url=MONGODB_URI # Correct: Uses URI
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

# Optional Image Agent (DALL-E)
image_agent = None
if dalle_available:
    image_agent = Agent(
        name="Image Agent 🎨",
        model=OpenAIChat(id="gpt-4o-mini"),
        tools=[DalleTools(model="dall-e-3", size="1024x1024", quality="hd", style="vivid")],
        storage=MongoDbStorage(
            collection_name="image_agent_sessions",
            db_url=MONGODB_URI # Correct: Uses URI
        ),
        add_history_to_messages=True,
        markdown=True,
        show_tool_calls=True,
        instructions=[
            "You are an AI artist. When the user asks for an image, use the DALL-E tool to create it.",
            "Describe the generated image in detail.",
        ],
    )

# Optional YouTube Agent
youtube_agent = None
if youtube_available:
    youtube_agent = Agent(
        name="YouTube Agent ▶️",
        model=OpenAIChat(id="gpt-4o-mini"),
        tools=[YouTubeTools()],
        storage=MongoDbStorage(
            collection_name="youtube_agent_sessions",
            db_url=MONGODB_URI # Correct: Uses URI
        ),
        add_history_to_messages=True,
        markdown=True,
        show_tool_calls=True,
        instructions=[
            "You are a YouTube video expert. Use the YouTube tool to analyze and answer questions about videos.",
        ],
    )

# Compile all agents
agents = [web_agent, finance_agent, knowledge_agent, file_upload_agent]
if image_agent:
    agents.append(image_agent)
if youtube_agent:
    agents.append(youtube_agent)

# === PLAYGROUND APP ===
app = Playground(agents=agents).get_app()

# === FILE UPLOAD ENDPOINT ===
router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), agent_id: str = Form(...)):
    """Handle file upload for the agent."""
    logger.info(f"File upload request: {file.filename}, agent_id: {agent_id}")
    
    # Save the uploaded file
    dest = UPLOAD_DIR / file.filename
    try:
        with dest.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        logger.info(f"File saved to {dest}")
    except Exception as e:
        logger.error(f"Failed to save file: {e}")
        return JSONResponse(status_code=500, content={"error": f"Failed to save file: {e}"})
    
    # Process file based on agent_id
    if agent_id == "file_uploader_agent_001":
        try:
            # Get file extension to determine the correct reader and knowledge base
            ext = file.filename.split(".")[-1].lower()
            
            # For text files, directly create a Document object
            if ext in ['txt', 'text']:
                try:
                    logger.info(f"Reading text file: {dest}")
                    with open(dest, 'r') as f:
                        content = f.read()
                    # Create Document object manually
                    documents = [Document(content=content, name=file.filename)]
                    kb = text_kb
                    kb_type = "TEXT"
                    logger.info(f"Created Document object from text file: {file.filename}")
                except Exception as e:
                    logger.error(f"Error reading text file: {e}")
                    return JSONResponse(
                        status_code=500, 
                        content={"error": f"Error reading text file: {str(e)}"}
                    )
            else:
                # Select the appropriate reader and knowledge base
                if ext == "pdf":
                    reader = PDFReader()
                    kb = pdf_kb
                    kb_type = "PDF"
                elif ext == "csv":
                    reader = CSVReader()
                    kb = csv_kb
                    kb_type = "CSV"
                elif ext == "docx":
                    reader = DocxReader()
                    kb = docx_kb
                    kb_type = "DOCX"
                elif ext == "json":
                    reader = JSONReader()
                    kb = json_kb
                    kb_type = "JSON"
                else:
                    logger.error(f"Unsupported file type: {ext}")
                    return JSONResponse(
                        status_code=400,
                        content={"error": f"Unsupported file type: {ext}"}
                    )
                
                # Read the documents from the file
                logger.info(f"Reading file with {reader.__class__.__name__}")
                documents = reader.read(dest)
            
            if not documents:
                logger.error(f"No documents extracted from {file.filename}")
                return JSONResponse(
                    status_code=400, 
                    content={"error": f"Failed to extract content from {file.filename}"}
                )
            
            logger.info(f"Extracted {len(documents)} documents from {file.filename}")

            # Ensure vector DB is connected before loading (Removed explicit connect call as client is now shared)
            # if hasattr(kb, 'vector_db') and hasattr(kb.vector_db, 'connect'):
            #     try:
            #         logger.info(f"Attempting to connect vector_db for {kb.__class__.__name__}...")
            #         kb.vector_db.connect() # Attempt explicit connection
            #         logger.info(f"Vector DB connected successfully for {kb.__class__.__name__}.")
            #     except Exception as connect_err:
            #         logger.error(f"Failed to explicitly connect vector_db for {kb.__class__.__name__}: {connect_err}")
            #         # Decide if you want to return an error here or proceed cautiously
            #         # return JSONResponse(status_code=500, content={"error": f"Failed to connect vector DB: {connect_err}"})


            # Load the documents into the specific knowledge base
            logger.info(f"Loading documents into {kb.__class__.__name__}")
            kb.load_documents(documents, upsert=True) # This is where the error occurred (line 356 originally)

            # Also load into the combined knowledge base
            # Ensure combined_kb's vector_db is also using the shared client (it should be, based on global init)
            logger.info("Loading documents into combined knowledge base")
            combined_kb.load_documents(documents, upsert=True)
            
            logger.info(f"Successfully processed {file.filename}")
            return {
                "filename": file.filename,
                "type": kb_type,
                "chunks": len(documents),
                "message": f"Successfully ingested {file.filename} into {kb_type} knowledge base."
            }
        
        except Exception as e:
            logger.error(f"Error processing file: {e}")
            import traceback
            traceback.print_exc()
            return JSONResponse(
                status_code=500, 
                content={"error": f"Failed to process file: {str(e)}"}
            )
    
    else:
        logger.error(f"Invalid agent_id: {agent_id}")
        return JSONResponse(
            status_code=400, 
            content={"error": "Invalid agent_id. Only file_uploader_agent_001 supports file uploads."}
        )

# Add the router to the app
app.include_router(router)

if __name__ == "__main__":
    try:
        # Initialize knowledge base
        logger.info("Loading initial knowledge base (Thai Recipes PDF)...")
        knowledge_base.load(recreate=False) # Uncommented: Should work now
        logger.info("Knowledge base loaded successfully")
        
        # Start the playground app
        logger.info("\n🚀 Agno MongoDB + Voyage AI Launchpad: Multi-Agent Playground is LIVE! 🚀\n")
        logger.info("Agents available:")
        for agent in agents:
            logger.info(f"- {agent.name}")
        logger.info("\nOpen http://localhost:3000 (Agent UI) and connect to http://localhost:7777 (this server)\n")
        
        # Run the 'app' instance defined in *this* file (playground.py)
        serve_playground_app("playground:app", reload=True, port=7777)
    
    except Exception as e:
        logger.error(f"Error starting playground: {e}")
        import traceback
        traceback.print_exc()
