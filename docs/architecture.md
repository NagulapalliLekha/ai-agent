# AI Agent Architecture

This document describes the complete agentic framework,
including memory, routing, validation, and error handling.

┌──────────────────────────────────────────────┐
│                  FRONTEND                    │
│            (React Web Application)            │
│                                              │
│  - Chat UI                                   │
│  - Enter key submit                          │
│  - session_id                                │
│                                              │
└───────────────────┬──────────────────────────┘
                    │ HTTP / JSON
                    ▼
┌──────────────────────────────────────────────┐
│              BACKEND (FastAPI)                │
│                                              │
│  ┌────────────────────────────────────────┐  │
│  │ SESSION MANAGER (AUTHORITY)             │  │
│  │                                        │  │
│  │ - session_id                           │  │
│  │ - full_chat_history (SQLite)           │  │
│  │ - last_answer                          │  │
│  │ - last_numeric_answer                  │  │
│  │ - last_task_type                       │  │
│  │ - user_profile (name, etc.)            │  │
│  └───────────────┬────────────────────────┘  │
│                  │                           │
│                  ▼                           │
│  ┌────────────────────────────────────────┐  │
│  │ INPUT GUARD NODE                       │  │
│  │                                        │  │
│  │ - invalid syntax detection              │  │
│  │ - incomplete input check                │  │
│  │ - normalize input                       │  │
│  └───────────────┬────────────────────────┘  │
│                  │                           │
│                  ▼                           │
│  ┌────────────────────────────────────────┐  │
│  │ ROUTER (STRICT ENUM)                    │  │
│  │                                        │  │
│  │ → CHAT                                 │  │
│  │ → TASK                                 │  │
│  │ → COMMAND                              │  │
│  └───────┬───────────────┬──────────────┘  │
│          │               │                 │
│          ▼               ▼                 │
│  ┌──────────────┐  ┌──────────────┐       │
│  │ CHAT AGENT   │  │ PLANNER AGENT │       │
│  │ (text only)  │  │ (steps only)  │       │
│  └──────┬───────┘  └──────┬───────┘       │
│         │                  │               │
│         ▼                  ▼               │
│  ┌──────────────┐  ┌──────────────┐       │
│  │ FORMATTER    │  │ EXECUTOR     │       │
│  │ (safe reply) │  │ (TOOLS ONLY) │       │
│  └──────┬───────┘  └──────┬───────┘       │
│         │                  │               │
│         └──────────┬───────┘               │
│                    ▼                       │
│        ┌────────────────────────────────┐ │
│        │ VALIDATOR (CODE-BASED)          │ │
│        │                                │ │
│        │ - recompute                    │ │
│        │ - consistency check            │ │
│        └──────────────┬─────────────────┘ │
│                       │                   │
│                       ▼                   │
│        ┌────────────────────────────────┐ │
│        │ ❗ ERROR HANDLER (AUTHORITY)    │ │
│        │                                │ │
│        │ - retry / stop decision        │ │
│        │ - prevent hallucination        │ │
│        │ - prevent infinite loops       │ │
│        └──────────────┬─────────────────┘ │
│                       │                   │
│                       ▼                   │
│        ┌────────────────────────────────┐ │
│        │ MEMORY WRITER                  │ │
│        │                                │ │
│        │ - save chat history            │ │
│        │ - update structured state      │ │
│        └────────────────────────────────┘ │
│                                              │
└──────────────────────────────────────────────┘