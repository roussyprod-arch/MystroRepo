Groq Orchestrator (local)
========================

Idea: start a tiny local assistant that can talk to multiple AI providers (Gemini, Mistral, OpenRouter, HuggingFace, GROQ) as separate agents, run a chat-like prompt against all of them, and aggregate results. It also allows basic file workspace interactions so you can modify local files as part of your tasks.

Important: keep your API keys secure. Do not commit them. The code reads keys from environment variables. This repository does not commit secrets.

How to use (minimal steps):
- Local (no Docker):
  - Create a Python virtual environment and install dependencies
    - Windows: `python -m venv venv && .\\venv\\Scripts\\activate`
    - macOS/Linux: `python3 -m venv venv && source venv/bin/activate`
  - Install: `pip install -r requirements.txt`
  - Set up environment variables (endpoints and API keys) via a .env file loaded by your shell or your OS:
    - See .env.example for a template
  - Run the chat UI: `python -m groq_orchestrator.api_server` (ou `dev_start` si vous utilisez le loader)
- Docker (optionnel):
  - Installez Docker puis activez Docker Desktop
  - Lancez: `docker compose up -d` dans le répertoire racine du repo
  - Accédez à: http://localhost:5000
- UI enrichie et API:
  - Utilisez l’UI web ou l’API REST pour les tests
- Install dependencies: pip install -r requirements.txt
- Set up environment variables for endpoints and API keys, for example in a .env file loaded by your shell or your OS:
  GROQ_URL=https://api.example.com/v1/ai
  GROQ_API_KEY=your_groq_key
  GEMINI_URL=https://gemini.example/v1/generate
  GEMINI_API_KEY=your_gemini_key
  MISTRAL_URL=https://mistral.example/v1/generate
  MISTRAL_API_KEY=your_mistral_key
  OPENROUTER_URL=https://openrouter.example/v1/generate
  OPENROUTER_API_KEY=your_openrouter_key
  HUGGINGFACE_URL=https://huggingface.example/v1/generate
  HUGGINGFACE_API_KEY=your_hf_key

- Set a working directory where you want to operate: export WORKDIR=/path/to/project
- Run the chat: python -m groq_orchestrator.chat_cli
- Interact with the chat, use !cd to switch workspace, !exit to quit

- Notes:
- This is a prototype. The actual REST endpoints and payload formats depend on each provider.
- You may need to adapt the provider adapters to match the real API contracts.
- Local editing endpoints:
  - You can modify local files via the REST endpoint /api/v1/edit by sending a JSON body {"path": "path/to/file", "content": "new content"}.
  - Example using curl:
    curl -X POST http://localhost:5000/api/v1/edit -H "Content-Type: application/json" -d '{"path":"examples/hello.txt","content":"Hello world"}'
Nouvelle section: Déploiement sans Docker
- Path 1: Déployer manuellement sur votre PC (virtualenv)
  1) Installer Python et créer un env virtuel, activer.
     - Windows: `python -m venv venv && .\\venv\\Scripts\\activate`
     - macOS/Linux: `python3 -m venv venv && source venv/bin/activate`
  2) Installer les dépendances: `pip install -r requirements.txt`
  3) Définir les variables d’environnement GROQ_URL etc. (ou un fichier .env et loader manuelle) – exemple:
     GROQ_URL=https://api.example.com/v1/ai
     GROQ_API_KEY=your_groq_key
     GEMINI_URL=https://gemini.example/v1/generate
     GEMINI_API_KEY=your_gemini_key
  4) Lancer le serveur sans Docker:
     - `python -m groq_orchestrator.api_server` ou
     - `python -m groq_orchestrator.dev_start` (charge le .env et lance le serveur)
- Path 2: Utiliser le script dev_start.py pour charger .env et lancer le serveur
  - Assurez-vous de créer un fichier .env avec vos clés et endpoints
- Path 3: Ouvrir l’UI
  - URL: http://localhost:5000
- Path 4: Tests rapides
  - Utilisez le CLI: `python -m groq_orchestrator.chat_cli`
