# NHS Operational Incident Command Agent

A **multi-agent workflow** built on **Microsoft Foundry** using the **Microsoft Agent Framework** that supports NHS operational incident command — not clinical decision-making. Includes a **Flask web application** styled with the official **NHS.UK Frontend** design system.

## What It Does

When an operational incident occurs (ED overcrowding, bed shortages, IT outages, staffing gaps), this system processes situation updates through three specialised AI agents in sequence:

| Agent | Role |
|-------|------|
| **Situation Assessment** | Parses raw updates, extracts key metrics, determines OPEL level |
| **Impact & Risk** | Assesses patient flow, safety risks, staff pressure; projects trajectory |
| **Action & Coordination** | Produces prioritised action plan and leadership-ready SITREP |

Each agent builds on the output of the previous one, demonstrating true multi-agent orchestration with observable handoffs.

## Architecture

```
User Input (incident report)
        │
        ▼
┌─────────────────────┐
│  Situation Assessment│  → Structured facts, OPEL level, bottlenecks
│  Agent               │
└─────────┬───────────┘
          │ handoff
          ▼
┌─────────────────────┐
│  Impact & Risk      │  → Risk register, escalation assessment, trajectory
│  Agent               │
└─────────┬───────────┘
          │ handoff
          ▼
┌─────────────────────┐
│  Action &           │  → Action plan, comms, SITREP report
│  Coordination Agent │
└─────────────────────┘
          │
          ▼
    Final Response (SITREP + actions)
```

## Project Structure

```
├── main.py                 # Hosted agent — 3-stage AI pipeline
├── instructions.py         # System prompts for all three agents
├── scenarios.py            # 5 mock NHS incident scenarios for testing
├── requirements.txt        # Agent dependencies
├── agent.yaml              # Foundry hosted agent metadata
├── Dockerfile              # Container build (linux/amd64)
├── .env.template           # Environment variable template
├── ABOUT.md                # Detailed guide — architecture, clinical terms, how it was built
├── webapp/
│   ├── app.py              # Flask web application
│   ├── requirements.txt    # Web app dependencies
│   ├── templates/          # Jinja2 HTML templates (NHS.UK Frontend)
│   │   ├── base.html       # Base layout — header, nav, footer
│   │   ├── index.html      # Homepage — persona selection
│   │   ├── dashboard.html  # Persona dashboard — scenarios & report link
│   │   ├── report.html     # Incident report form
│   │   ├── loading.html    # Analysis in-progress — agent step indicator
│   │   ├── results.html    # 3-stage results display
│   │   └── scenarios.html  # Demo scenarios browser
│   └── static/
│       ├── css/app.css     # Custom NHS-branded styles
│       └── js/app.js       # Client-side JavaScript
└── README.md
```

## Prerequisites

- Python 3.10+
- An Azure AI Foundry project with a GPT-4o (or equivalent) model deployed
- Azure CLI authenticated (`az login`)

> **Windows ARM64 note:** The `grpcio` dependency (required by the telemetry exporter) does not have pre-built wheels for Windows ARM64. Use **WSL** or an **x64 Python** install for local development. Docker deployment (linux/amd64) works out of the box.

## Setup

1. **Create a virtual environment and install dependencies:**

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/macOS
   source .venv/bin/activate

   pip install -r requirements.txt
   ```

2. **Configure environment variables:**

   ```bash
   cp .env.template .env
   ```

   Edit `.env` with your Foundry project endpoint and model deployment name.

3. **Run locally:**

   ```bash
   python main.py
   ```

   The agent HTTP server starts on `http://localhost:8088`.

4. **Test with a scenario:**

   ```bash
   curl -X POST http://localhost:8088/responses \
     -H "Content-Type: application/json" \
     -d '{"input": "ED at 187% capacity. 11 ambulances queuing. 3 beds available Trust-wide. Nursing at 72%. 14 patients MFFD."}'
   ```

## Debugging

Install debug dependencies:

```bash
pip install debugpy agent-dev-cli --pre
```

Then use VS Code **Run and Debug** → **Debug NHS Incident Command Agent (HTTP Server)** to launch with the Agent Inspector UI.

## Deploy to Foundry

Build and deploy as a hosted agent:

```bash
# Build container (must target linux/amd64)
docker build --platform linux/amd64 -t nhs-incident-command .

# Tag and push to ACR, then deploy via Foundry
# See: https://learn.microsoft.com/azure/ai-foundry/agents/concepts/hosted-agents
```

## Web Application

The `webapp/` folder contains a Flask front-end styled with the **NHS.UK Frontend v10.4.1** design system.

### Four Personas

| Persona | Role | Colour |
|---------|------|--------|
| Incident Commander | Silver Command lead | NHS Blue |
| Clinical Lead | ED Consultant / Medical Director | NHS Red |
| Site Manager | Flow / Bed Manager | NHS Green |
| Trust Executive | Gold Command / Board level | Purple |

### Running the Web App

```bash
pip install -r webapp/requirements.txt
cd webapp
flask run --port 8085
```

Open `http://127.0.0.1:8085` — select a persona, choose a demo scenario or write your own incident report, and the three AI agents will analyse it in sequence.

### Five Demo Scenarios

Five realistic NHS scenarios are included in `scenarios.py`:

| Scenario | Description |
|----------|-------------|
| ED Overcrowding | ED at 187%, ambulance queuing, severe bed shortage |
| IT Outage | Trust-wide EPR/clinical systems down |
| Winter Pressure | 97% occupancy, norovirus outbreak, neighbouring trust diverting |
| Mass Casualty | ED at 203% after major RTC, major incident declared |
| Discharge Crisis | 32% MFFD rate blocking acute flow system-wide |

## Azure AI Foundry Features Demonstrated

- **Multi-agent orchestration** — Sequential workflow with 3 specialised agents
- **Role separation** — Each agent has a distinct operational responsibility
- **Grounding** — Agent prompts reference NHS OPEL framework, SBAR/SITREP templates
- **Observability** — Agent-to-agent handoffs visible in Foundry traces
- **Responsible AI** — Explicitly non-clinical, advisory only, with disclaimers

## Disclaimer

This system is for **operational advisory purposes only**. It does not provide clinical advice, diagnoses, or treatment recommendations. All decisions must be validated by appropriate clinical and operational leaders.
