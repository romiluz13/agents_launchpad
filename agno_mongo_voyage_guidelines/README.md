# Agno MongoDB Voyage AI Launchpad

A minimal example demonstrating how to build an AI agent using the Agno framework with MongoDB as the vector database and Voyage AI for embeddings.

This project aims to be the leanest possible starting point for building your own AI agents with this specific tech stack.

## Features

*   **Agno Framework:** Leverages the Agno library for agent creation and management.
*   **MongoDB Vector Store:** Uses MongoDB Atlas Vector Search for storing and retrieving knowledge.
*   **Voyage AI Embeddings:** Integrates Voyage AI for generating high-quality text embeddings.
*   **Basic RAG:** Implements a simple Retrieval-Augmented Generation pattern.
*   **Persistent Storage:** Stores agent conversation history in MongoDB.
*   **Dockerized MongoDB:** Includes a script to easily run MongoDB locally using Docker.

## Getting Started

### Prerequisites

*   Python 3.10+
*   Docker (for running MongoDB locally)
*   MongoDB Atlas account (for production or cloud usage) - A free tier is available.
*   Voyage AI API Key

### Setup

1.  **Clone the repository (or create the project):**
    ```bash
    # If cloned:
    # git clone <your-repo-url>
    # cd agno-mongo-voyage-launchpad 
    # If creating manually, ensure you are in the agno_mongo_voyage_guidelines directory
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables:**
    *   Copy the example environment file:
        ```bash
        cp .env.example .env
        ```
    *   Edit the `.env` file and add your actual credentials:
        ```dotenv
        # .env
        MONGODB_URI="mongodb://localhost:27017" # Or your MongoDB Atlas connection string
        MONGODB_DB_NAME="agno_launchpad"
        MONGODB_COLLECTION_NAME="agent_sessions"
        MONGODB_VECTOR_COLLECTION_NAME="knowledge_vectors"
        MONGODB_VECTOR_INDEX_NAME="vector_index" # Ensure this index exists in Atlas Vector Search

        VOYAGE_API_KEY="your_voyage_api_key"

        # Optional: Specify Voyage AI model if needed (defaults are usually fine)
        # VOYAGE_EMBEDDING_MODEL="voyage-2" 
        ```
        **Important MongoDB Atlas Note:** You need to manually create a Vector Search index on your `MONGODB_VECTOR_COLLECTION_NAME` collection in MongoDB Atlas. Configure it to use the correct number of dimensions for your Voyage AI model (e.g., 1024 for `voyage-2`). Name the index `MONGODB_VECTOR_INDEX_NAME`.

5.  **Run local MongoDB (Optional):**
    If you are not using MongoDB Atlas, you can start a local MongoDB instance using Docker:
    ```bash
    chmod +x run_mongodb.sh
    ./run_mongodb.sh
    ```
    Use `mongodb://mongoadmin:REMOVED_SECRET@localhost:27017` as your `MONGODB_URI` in the `.env` file if using this local setup.

### Running the Example

1.  **Load Knowledge (Optional but Recommended):**
    Run the knowledge setup script to add some sample data to your MongoDB vector store.
    ```bash
    python knowledge_setup.py
    ```
    *Note: This script might need adjustments based on the sample data source you choose.*

2.  **Run the Basic Agent:**
    Interact with the agent via the command line:
    ```bash
    python basic_agent.py
    ```

3.  **Run the UI (If `ui_launcher.py` is implemented):**
    ```bash
    # Example using FastAPI/Uvicorn
    # uvicorn ui_launcher:app --reload --port 3000 
    ```

## Beautiful Agent UI (Next.js)

Agno provides a beautiful, open source Agent UI built with Next.js and TypeScript. This UI lets you chat with your agents, view their memory, knowledge, and more—all from a modern, visually impressive web interface.

### How It Works
- **Frontend:** Next.js Agent UI (runs on http://localhost:3000)
- **Backend:** Your local Agno Playground server (runs on http://localhost:7777)
- **Connection:** The UI connects to your backend via API—no data leaves your machine!

### 1. Run Your Playground Server (Backend)

Make sure your environment variables are set (see above), then start your playground server:

```bash
python playground.py
```

This will start a FastAPI server on http://localhost:7777.

### 2. Set Up the Agent UI (Frontend)

In a new terminal, run:

```bash
npx create-agent-ui@latest
cd agent-ui
npm install
npm run dev
```

This will start the Agent UI on http://localhost:3000.

### 3. Connect the UI to Your Agent

- Open http://localhost:3000 in your browser.
- In the UI, select the `localhost:7777` endpoint to connect to your local playground server.
- Start chatting with your MongoDB + Voyage AI agent!

### Advanced: Customizing the UI
- The Agent UI is fully open source—customize it to match your brand or workflow.
- Add more agents, tools, or knowledge sources in `playground.py` and they will appear in the UI.

### Stack Synergy
This setup demonstrates the seamless integration of Agno (agent orchestration), Voyage AI (embeddings), and MongoDB Atlas (vector search and storage), all accessible through a beautiful, modern UI.

## Project Structure

```
agno_mongo_voyage_guidelines/
├── .env                 # Local environment variables (DO NOT COMMIT)
├── .env.example         # Example environment variables
├── README.md            # This file
├── basic_agent.py       # Core agent logic
├── config.py            # Configuration and environment variable loading
├── knowledge_setup.py   # Script to load initial knowledge into MongoDB
├── requirements.txt     # Python dependencies
├── run_mongodb.sh       # Script to run MongoDB locally via Docker
└── sample_knowledge/    # (Optional) Directory for sample knowledge files
    └── sample.txt       # Example text file for knowledge base
# └── ui_launcher.py     # (Optional) Basic web UI launcher
```

## Contributing

This is intended as a starting point. Feel free to expand upon it! Contributions are welcome.

## MongoDB Lens MCP: The Ultimate MongoDB DevOps/Admin Tool for the Launchpad

MongoDB Lens MCP is now a core part of the developer experience for the Agno MongoDB + Voyage AI Launchpad. It enables full-featured, safe, and powerful MongoDB management directly from Cursor, separate from agent logic. This is crucial for open source onboarding, troubleshooting, and DB admin/devops—making it easy for any developer to inspect, manage, and optimize MongoDB instantly after cloning the repo.

**Key Points:**
- MongoDB Lens MCP is NOT connected to agents. It is for developers/admins only.
- Use it to list collections, inspect indexes, analyze schemas, run queries, and manage your database—all from Cursor.
- Part of the "clone, configure, run, and explore" workflow for open source and enterprise use.

### Setup Instructions
1. **Install MongoDB Lens MCP via NPX:**
   ```bash
   npx -y mongodb-lens@latest "<your-mongodb-connection-string>"
   ```
   (Or add it to Cursor MCP panel as shown below.)
2. **Add to Cursor MCP Panel:**
   - Name: `mongodb-lens`
   - Command: `npx`
   - Args:
     ```
     -y
     mongodb-lens@latest
     <your-mongodb-connection-string>
     ```
3. **Reload Cursor.**
4. **Use the rich set of tools in Cursor for DB admin/devops.**

**This makes MongoDB management seamless for all contributors and is a key part of the open source onboarding story!** 