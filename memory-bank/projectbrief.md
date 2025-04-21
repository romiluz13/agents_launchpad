# Project Brief: Agno MongoDB + Voyage AI Launchpad

## Core Requirements & Goals
- Build the world's best open-source AI agent launchpad, inspired by and always referencing the Agno Cookbook.
- **MongoDB Atlas is the backbone for all storage, memory, and vector search.**
- **Voyage AI is the default embedder (now part of MongoDB).**
- Showcase Agno (agent orchestration and UI), MongoDB Atlas, and Voyage AI as the most flexible, powerful, and extensible stack for agentic AI.
- Target global developers, LinkedIn, GitHub—anyone wanting to build, extend, or demo advanced AI agents with minimal setup.
- Philosophy: "Clone, Configure ENV, Run, Explore."
- Zero-friction onboarding, beautiful UI, and real-world extensibility.
- **Showcase as many tools and use cases as possible** (web search, finance, image, YouTube, file upload, multimodal, teams, admin, analytics, etc.) to prove the stack's flexibility and power.

## Scope
- Multi-agent playground (Web, Finance, Knowledge, Image, File Upload, Multimodal, Teams, Admin, Analytics, etc.), with cookbook-inspired patterns.
- All agents use MongoDB Atlas for storage and Voyage AI for embeddings.
- Agent UI (Next.js, Agno Agent UI) for beautiful, modern interaction and management.
- File upload and custom knowledge ingestion.
- Ready for business/enterprise extension and open source adoption.
- Designed to be a blueprint for real-world, data-aware AI applications.

## MCP as DevOps/DB Admin Tool
- **mongo-mcp** is highlighted as a devops and database admin tool for MongoDB Atlas. It enables any developer to inspect, create, and manage collections and indexes, seed data, and debug schema issues—without needing to connect agents directly to MCP.
- This pattern is recommended for open source and enterprise projects: use mongo-mcp for setup, onboarding, and DB management, while agents use direct MongoDB integration for runtime operations.
- This approach makes onboarding and setup for open source projects much easier—just document these steps in your README and anyone can set up the DB in minutes, even without deep MongoDB knowledge.
- MongoDB Lens MCP server is included as a crucial devops/admin tool for managing MongoDB directly from Cursor, making database setup, inspection, and management seamless for developers. This is not connected to agents, but is a core part of the clone, configure, run, and explore workflow.

## MCP Clarification
- mongo-mcp is only used to help us build and manage the AI launchpad (for DB ops/dev). It is not required for agent operation or demo.
- Later, agents can be connected to any other MCP server (not just mongo-mcp) that supports Agno, for additional tool integrations.