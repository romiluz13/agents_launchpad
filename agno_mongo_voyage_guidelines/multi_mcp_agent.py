from dotenv import load_dotenv
import os
import asyncio
from pathlib import Path

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.storage.mongodb import MongoDbStorage
from agno.vectordb.mongodb import MongoDb
from agno.embedder.voyageai import VoyageAIEmbedder
from agno.tools.mcp import MCPTools

# The import for MCP might be different based on your installation
# Try one of these imports:
# try:
#     # Standard import if using mcp-py
#     from mcp import ClientSession, StdioServerParameters
#     from mcp.client.stdio import stdio_client
# except ImportError:
#     try:
#         # Alternative import from agno's MCP implementation
#         from agno.tools.mcp.client import ClientSession, StdioServerParameters, stdio_client
#     except ImportError:
#         print("Error: MCP package not found. Please install it with:")
#         print("pip install mcp-py")
#         print("or check Agno's documentation for MCP setup.")
#         exit(1)

# Force using the import from agno's MCP implementation
try:
    from agno.tools.mcp.client import ClientSession, StdioServerParameters, stdio_client
except ImportError:
    print("Error: Could not import MCP components from agno.tools.mcp.client.")
    print("Please ensure the agno package is installed correctly.")
    exit(1)

# Load environment variables
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "agno_launchpad")
MONGODB_VECTOR_COLLECTION_NAME = os.getenv("MONGODB_VECTOR_COLLECTION_NAME", "knowledge_vectors")
MONGODB_VECTOR_INDEX_NAME = os.getenv("MONGODB_VECTOR_INDEX_NAME", "vector_index")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY")
VOYAGE_EMBEDDING_MODEL = os.getenv("VOYAGE_EMBEDDING_MODEL", "voyage-2")
MONDAY_API_TOKEN = os.getenv("MONDAY_API_TOKEN")

async def create_multi_mcp_agent():
    """Create an agent with multiple MCP servers, including Monday.com."""
    
    # Set up the Monday.com MCP server parameters
    monday_server_params = StdioServerParameters(
        command="npx",
        args=[
            "@mondaydotcomorg/monday-api-mcp",
            "-t",
            MONDAY_API_TOKEN,
        ],
    )
    
    # Set up the filesystem MCP server parameters (for local file access)
    filesystem_server_params = StdioServerParameters(
        command="npx",
        args=[
            "-y",
            "@modelcontextprotocol/server-filesystem",
            str(Path(__file__).parent),  # Use the current directory
        ],
    )

    # Initialize vector search with MongoDB and Voyage AI
    vector_db = MongoDb(
        collection_name=MONGODB_VECTOR_COLLECTION_NAME,
        db_url=MONGODB_URI,
        db_name=MONGODB_DB_NAME,
        search_index_name=MONGODB_VECTOR_INDEX_NAME,
        embedder=VoyageAIEmbedder(api_key=VOYAGE_API_KEY, model=VOYAGE_EMBEDDING_MODEL),
    )

    # Initialize both MCP services
    async with stdio_client(monday_server_params) as (monday_read, monday_write):
        async with ClientSession(monday_read, monday_write) as monday_session:
            monday_tools = MCPTools(
                session=monday_session,
                description="Monday.com tools for boards, items, columns, and users",
                name="monday"
            )
            await monday_tools.initialize()
            
            async with stdio_client(filesystem_server_params) as (fs_read, fs_write):
                async with ClientSession(fs_read, fs_write) as fs_session:
                    filesystem_tools = MCPTools(
                        session=fs_session,
                        description="Filesystem tools for reading and writing files",
                        name="filesystem"
                    )
                    await filesystem_tools.initialize()
                    
                    # Create and configure the agent
                    agent = Agent(
                        name="Multi-MCP Agent",
                        model=OpenAIChat(id="gpt-4o"),
                        tools=[monday_tools, filesystem_tools],
                        storage=MongoDbStorage(
                            collection_name="multi_mcp_sessions", 
                            db_url=MONGODB_URI, 
                            db_name=MONGODB_DB_NAME
                        ),
                        add_history_to_messages=True,
                        markdown=True,
                        vector_db=vector_db,
                        instructions="""You are a powerful assistant with multiple capabilities:

1. Monday.com Integration:
   - You can create and manage Monday.com boards, items, and columns
   - You can update items, change column values, and move items between groups
   - You can retrieve board schemas and user information

2. Local File Access:
   - You can read and list files in the local project directory
   - You can analyze file contents and provide insights

Always provide clear, concise responses and confirm when actions are completed successfully.
When asked about capabilities, explain both Monday.com and filesystem features.
"""
                    )
                    
                    print("Multi-MCP Agent is ready (Monday.com + Filesystem). Type 'exit' to quit.")
                    
                    while True:
                        try:
                            user_input = input("You: ")
                            if user_input.lower() == "exit":
                                print("Goodbye!")
                                break
                            
                            await agent.aprint_response(user_input, stream=True)
                        except KeyboardInterrupt:
                            print("\nGoodbye!")
                            break

if __name__ == "__main__":
    # Check if required environment variables are set
    missing_vars = []
    if not MONGODB_URI:
        missing_vars.append("MONGODB_URI")
    if not VOYAGE_API_KEY:
        missing_vars.append("VOYAGE_API_KEY")
    if not MONDAY_API_TOKEN:
        missing_vars.append("MONDAY_API_TOKEN")
        
    if missing_vars:
        print("Error: The following environment variables are not set:")
        for var in missing_vars:
            print(f"- {var}")
        print("\nPlease add them to your .env file.")
        print("For Monday.com API token: https://monday.com/developers/v2/api_keys")
        exit(1)
        
    # Run the agent
    asyncio.run(create_multi_mcp_agent()) 