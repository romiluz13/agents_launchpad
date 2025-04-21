# Tech Context

## Technologies Used
- Python 3.10+
- Agno (agent orchestration, cookbook-driven, Agent UI)
- **MongoDB Atlas (backbone for all storage, memory, and vector DB)**
- **Voyage AI (embeddings, now part of MongoDB)**
- Next.js (Agent UI frontend)
- FastAPI (backend playground server)
- python-dotenv (for .env loading)

## Development Setup
- `.env` file in `agno_mongo_voyage_guidelines/` (auto-loaded by scripts)
- All dependencies in `requirements.txt`
- UI setup via `npx create-agent-ui@latest` (always use Agno Agent UI unless impossible)
- Backend runs on port 7777, frontend on port 3000
- Cookbook-driven agent and tool patterns for extensibility and real-world demos.

## Technical Constraints
- All storage and vector DB must use MongoDB Atlas
- All embeddings must use Voyage AI
- Must be easy to clone, configure, and run for any developer
- **Showcase as many tools and use cases as possible** (file upload, RAG, multimodal, teams, admin, analytics, etc.) to prove stack flexibility and power.

## Dependencies
- See `requirements.txt` for backend
- See `package.json` in `agent-ui/` for frontend

## MCP as DevOps/DB Admin Tool
- **mongo-mcp** is highlighted as a devops and database admin tool for MongoDB Atlas. It enables any developer to inspect, create, and manage collections and indexes, seed data, and debug schema issues—without needing to connect agents directly to MCP.
- This pattern is recommended for open source and enterprise projects: use mongo-mcp for setup, onboarding, and DB management, while agents use direct MongoDB integration for runtime operations.
- This approach makes onboarding and setup for open source projects much easier—just document these steps in your README and anyone can set up the DB in minutes, even without deep MongoDB knowledge.

## MCP Clarification
- mongo-mcp is only used for dev/DB management. Agents can later connect to any MCP server that supports Agno for additional integrations.

## MongoDB Lens MCP
- MongoDB Lens MCP is included as a devops/admin tool for MongoDB management from Cursor, not connected to agents, and part of the open source onboarding workflow. This enables developers to manage, inspect, and troubleshoot MongoDB instantly after cloning the repo.