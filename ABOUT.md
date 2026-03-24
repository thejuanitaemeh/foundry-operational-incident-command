# NHS Operational Incident Command — A Complete Guide

## What Is This Application?

This application is an **AI-powered operational decision support tool** built for the **NHS (National Health Service)**. It helps hospital operations teams respond to major incidents — things like emergency department overcrowding, IT system failures, or winter bed crises — by automatically analysing the situation and producing structured action plans.

Think of it as a **digital operations assistant** that can read a chaotic incident report and instantly produce:

1. A clear summary of what is happening right now
2. An assessment of the risks and what could go wrong next
3. A concrete action plan with named roles, timeframes, and a leadership-ready situation report

> **Important**: This is an **advisory system only**. It does not make clinical decisions about patient care. It handles the *operational* side — bed management, staffing, escalation procedures, and communications.

---

## The Problem It Solves

### Why Does Healthcare Need This?

When a hospital faces a major operational incident, the pressure is immense. Consider a real scenario:

> *"The Emergency Department is at 187% capacity. There are 11 ambulances queuing outside, unable to offload patients. Only 3 beds are available in the entire hospital. Staff are working beyond safe ratios."*

In this situation, an **operations manager** needs to:

- Understand the full picture across multiple data points (ED capacity, bed availability, staffing, ambulance delays, discharge rates)
- Assess the risks to patient safety
- Decide whether to escalate to senior leadership ("Silver Command" or "Gold Command")
- Create an action plan assigning tasks to specific people
- Communicate the situation to Trust leadership, the ambulance service, neighbouring hospitals, and NHS England

Traditionally, this analysis is done **manually** by experienced operations staff, often under extreme time pressure, in the middle of the night, with incomplete information. It can take **30-60 minutes** to produce a structured situation report — time that could be spent taking action.

### What This App Does Differently

This application compresses that analysis into **under a minute**. A staff member pastes or types their incident report, and three AI agents work sequentially to produce:

- A **Situation Assessment** with key metrics and an OPEL level
- A **Risk Analysis** with a severity-rated risk register and trajectory forecast
- An **Action Plan** with a SITREP (Situation Report) ready for leadership

This does not replace human judgement — every output carries a disclaimer that it is AI-generated and advisory only. But it gives operations teams a **structured starting point** so they can focus on decision-making and action rather than report writing.

### Real-World Relevance

- **NHS hospitals regularly operate at or above capacity**, especially during winter
- **OPEL 3 and OPEL 4 declarations** (explained below) are increasingly common
- **Staff shortages** mean fewer experienced people are available to run incident command
- **Time-critical decisions** (like diverting ambulances or activating mutual aid) need to happen within minutes, not hours
- **Standardised reporting** (SITREPs) is required by NHS England during major incidents, but producing them under pressure is error-prone

---

## Clinical and Operational Terms Explained

The application uses standard NHS operational terminology. Here is what each term means:

### OPEL (Operational Pressures Escalation Levels)

OPEL is the **national NHS framework** for categorising how much pressure a hospital is under. There are four levels:

| Level | Name | What It Means |
|-------|------|---------------|
| **OPEL 1** | Normal | The hospital is coping. Demand is manageable, beds are available, staffing is adequate. Normal operations continue. |
| **OPEL 2** | Moderate Pressure | The hospital is under increased pressure but can manage with focused actions. Some areas may be stretched (e.g., ED is busy, a few bed shortages). Targeted interventions are needed. |
| **OPEL 3** | Significant Pressure | The hospital is struggling significantly. ED may be over capacity, beds are critically low, staffing is below safe levels. **Silver Command** is typically activated. Escalation to the wider health system (ICB, neighbouring trusts) is required. |
| **OPEL 4** | Extreme Pressure | The hospital is in crisis. The system is at risk of failure. **Gold Command** is activated. National reporting to NHS England is required. Extraordinary measures are taken — ambulance diversions, cancellation of elective surgery, mutual aid from other hospitals. |

The first AI agent in this system **automatically determines the OPEL level** based on the data in the incident report.

### Silver Command and Gold Command

These come from the **NHS Command and Control Framework**, borrowed from the emergency services:

- **Silver Command (Tactical)**: A senior operational leader (usually a Director on call) takes control of the tactical response. They coordinate actions across the hospital — ED, wards, discharge teams, staffing. Silver Command is activated at **OPEL 3** or when a major incident is declared.

- **Gold Command (Strategic)**: The most senior level of response. Usually involves the Trust's Chief Executive or Medical Director. Gold Command makes strategic decisions — allocating budget, requesting mutual aid from other hospitals, communicating with NHS England and the media. Activated at **OPEL 4** or for incidents with Trust-wide impact.

### SITREP (Situation Report)

A **SITREP** is a structured report sent to senior leaders and external organisations during an incident. It follows the **SBAR format**:

- **S**ituation — What is happening right now
- **B**ackground — How we got here
- **A**ssessment — How bad is it and where is it heading
- **R**ecommendation — What needs to happen next

The third AI agent produces a **complete SITREP** in this format, ready for Trust leadership, the local Integrated Care Board (ICB), and NHS England regional teams.

### Other Key Terms

| Term | Meaning |
|------|---------|
| **ED** | Emergency Department (also known as A&E — Accident and Emergency) |
| **Trolley Breach** | When a patient waits in ED on a trolley for more than 12 hours. This is a nationally reported safety metric. |
| **Corridor Care** | When patients are placed in corridors because there are no available beds or cubicles. This is a patient safety concern. |
| **Ambulance Handover Delay** | When paramedics cannot hand over patients to ED staff because the department is full. Ambulances queue outside, unable to respond to new 999 calls. A national target is handover within 15 minutes. |
| **MFFD** | Medically Fit For Discharge — patients who no longer need hospital care but cannot leave (e.g., waiting for social care, care home placement, or community support). Also called "delayed discharges" or "stranded patients." |
| **Mutual Aid** | When one hospital asks neighbouring hospitals for help — for example, accepting patient transfers or lending staff. |
| **Full Capacity Protocol** | An emergency protocol activated when a hospital has no beds. It triggers extraordinary measures like opening escalation areas, converting day rooms, and cancelling elective admissions. |
| **EPR** | Electronic Patient Record — the hospital's main digital system for managing patient information. |
| **ICB** | Integrated Care Board — the local NHS organisation responsible for planning and funding healthcare services across a region. |
| **Trust** | An NHS Trust is an organisation that runs one or more hospitals. |

---

## How the Application Was Built

### Architecture Overview

The application has two main parts:

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   PART 1: Web Application (Flask)                               │
│   ─────────────────────────────────                             │
│   What the user sees and interacts with.                        │
│   Built with Python Flask, NHS.UK design system.                │
│   Runs on the user's machine or a web server.                   │
│                                                                 │
│   User selects a persona → enters incident details →            │
│   submits to the AI agent → sees the 3-stage results            │
│                                                                 │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           │  Sends incident text via API
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   PART 2: Hosted AI Agent (Microsoft Foundry)                   │
│   ───────────────────────────────────────────                   │
│   The AI brain. Runs as a Docker container on Azure.            │
│   Built with Microsoft Agent Framework SDK.                     │
│   Contains 3 specialised AI agents that run in sequence.        │
│                                                                 │
│   Agent 1: Situation Assessment                                 │
│        ↓ (passes output to next)                                │
│   Agent 2: Impact & Risk Analysis                               │
│        ↓ (passes output to next)                                │
│   Agent 3: Action & Coordination                                │
│                                                                 │
│   Returns all 3 outputs to the web app.                         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| AI Agent Runtime | Microsoft Foundry (Hosted Agent) | Runs the AI agent in a managed Docker container on Azure |
| Agent Framework | Microsoft Agent Framework SDK (`azure-ai-agentserver-core`) | Provides the base class and protocols for building hosted agents |
| AI Model | GPT-4o-mini (deployed on Azure AI) | The language model that generates the analysis text |
| Web Application | Flask (Python) | Serves the web interface and communicates with the hosted agent |
| Web Design | NHS.UK Frontend v10.4.1 | Official NHS design system — colours, typography, components |
| Authentication | Azure Identity (DefaultAzureCredential) | Handles secure authentication to Azure services |
| Container | Docker (python:3.12-slim) | Packages the agent code for deployment |
| Container Registry | Azure Container Registry (ACR) | Stores the Docker images |
| Infrastructure | Azure AI Foundry (Project + Account) | Manages the AI resources, model deployments, and agent hosting |

---

### Part 1: The Web Application

The web application is a **Flask** app in the `webapp/` folder. It provides a user-friendly interface styled to look like an official NHS digital service.

#### Four Personas

The app is designed around four NHS operational roles. Each persona sees tailored guidance and context:

| Persona | Role | Colour | What They Care About |
|---------|------|--------|---------------------|
| **Incident Commander** | Silver Command lead | NHS Blue (#005eb8) | Escalation decisions, resource deployment, system-wide coordination |
| **Clinical Lead** | ED Consultant / Medical Director | NHS Red (#d5281b) | Patient safety, clinical capacity, staff-to-patient ratios |
| **Site Manager** | Flow / Bed Manager | NHS Green (#007f3b) | Bed availability, discharge flow, ambulance offloading, ward capacity |
| **Trust Executive** | Gold Command / Board level | Purple (#330072) | Strategic overview, reputational risk, regulatory reporting, mutual aid |

#### Five Demo Scenarios

The app includes five realistic incident scenarios based on common NHS operational crises:

1. **ED Overcrowding** — Emergency Department at 187% capacity with ambulance queuing
2. **Major IT Outage** — Electronic Patient Record system failure across the Trust
3. **Winter Pressure** — High bed occupancy combined with norovirus outbreak and flu surge
4. **Mass Casualty** — ED at 200% capacity following a major road traffic collision
5. **Discharge Crisis** — 32% of patients are medically fit but unable to leave hospital

Each scenario contains detailed, realistic operational data — capacity percentages, bed counts, staffing numbers, and timeline information.

#### User Flow

1. **Homepage**: The user selects their role (persona)
2. **Dashboard**: They see their persona context and can either write their own incident report or pick a demo scenario
3. **Report Form**: They enter the incident details into a large text area
4. **Loading Screen**: The AI agents are working — a visual progress indicator shows each agent completing in sequence
5. **Results Page**: The three analysis stages are displayed with formatted tables, risk registers, and the SITREP

#### Key Technical Details

- The web app uses the **`azure-ai-projects`** Python SDK to communicate with the hosted agent
- It creates a **conversation**, sends the incident text, requests a **response** from the agent, then deletes the conversation
- Results are parsed from the agent's 3 output items and rendered as HTML (Markdown is converted to HTML using the `markdown` library)
- The NHS.UK Frontend design system is loaded from the official CDN (`nhsuk-frontend@10.4.1`)

---

### Part 2: The AI Agent

The AI agent is the core intelligence of the system. It is built using the **Microsoft Agent Framework SDK** and deployed as a **hosted agent** on **Microsoft Foundry**.

#### What Is a Hosted Agent?

A hosted agent is a Docker container that runs on Microsoft's infrastructure (Azure). It exposes an HTTP endpoint that follows the **Responses API** protocol. When the web application sends an incident report to this endpoint, the agent processes it and returns structured output.

The key advantage is that Microsoft manages the infrastructure — scaling, networking, health monitoring — while the developer focuses on the agent logic.

#### The Three-Agent Pipeline

Inside the single hosted agent container, there are **three logical AI agents** that run **sequentially**. Each one has a different role and system prompt (instructions):

##### Agent 1: Situation Assessment

**Purpose**: Parse the raw incident report and produce a clear operational picture.

**What it does**:
- Extracts key facts from free-text input
- Identifies the current OPEL level (1-4) with justification
- Highlights operational bottlenecks (patient flow, beds, staffing, infrastructure)
- Flags time-critical information

**Output includes**: A situation summary, a metrics table (ED capacity, available beds, staffing level, ambulance delays, delayed discharges), the assessed OPEL level, and a list of bottlenecks.

##### Agent 2: Impact & Risk Analysis

**Purpose**: Take the situation assessment and perform deeper risk analysis.

**What it does**:
- Assesses patient flow impacts (trolley breaches, corridor care, ambulance delays)
- Identifies safety risks with severity ratings (HIGH / MEDIUM / LOW)
- Evaluates staff pressure and burnout indicators
- Determines whether escalation thresholds have been crossed
- Projects what will happen in 2, 4, and 8 hours if no action is taken

**Output includes**: An impact assessment (patient flow, safety, staffing), a risk register table (risk, likelihood, impact, severity, mitigation), escalation recommendations, and a trajectory forecast.

##### Agent 3: Action & Coordination

**Purpose**: Turn the situation and risk assessments into a concrete action plan.

**What it does**:
- Maps identified risks to specific non-clinical actions from NHS operational playbooks
- Assigns each action to a named role (Ops Manager, Site Coordinator, Matron, etc.)
- Determines command structure activation (Silver/Gold Command, mutual aid)
- Produces a complete SITREP in SBAR format
- Sets review points for reassessment

**Output includes**: A prioritised action table (priority, action, owner, timeframe), communications plan (internal and external), command structure recommendation, and a full SITREP with disclaimer.

#### How Context Flows Between Agents

Each agent receives everything the previous agents produced:

```
Agent 1 receives:  [User's incident report]

Agent 2 receives:  [User's incident report]
                   + [Agent 1's situation assessment]

Agent 3 receives:  [User's incident report]
                   + [Agent 1's situation assessment]
                   + [Agent 2's risk analysis]
```

This is implemented by **accumulating text** after each agent completes. The accumulated context is passed as the user message to the next agent, so each agent has the full picture from all prior stages.

#### How the Agent Code Works (Simplified)

The agent is a Python class that extends `FoundryCBAgent` from the Microsoft Agent Framework:

```python
class NHSIncidentCommandAgent(FoundryCBAgent):

    def __init__(self):
        # Connect to Azure AI using the project endpoint
        self._ai_client = AIProjectClient(endpoint=..., credential=...)

    async def agent_run(self, context):
        # 1. Extract the incident text from the request
        user_input = self._extract_user_input(context)

        # 2. Get an OpenAI-compatible client from Azure
        client = await self._get_inference_client()

        # 3. Run each agent in sequence
        accumulated = user_input
        for agent_name, instructions in AGENTS:
            completion = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": accumulated},
                ],
            )
            agent_output = completion.choices[0].message.content
            accumulated += agent_output  # Pass to next agent

        # 4. Return all 3 outputs in the Responses API format
        return Response(output=output_items)
```

Each agent call is a standard **chat completion** request to GPT-4o-mini, with a specialised system prompt that tells the model what role to play and what format to use.

---

### How It Was Deployed

The deployment process involved several steps:

1. **Provision Azure Resources**:
   - Created an Azure AI Foundry account and project
   - Deployed the GPT-4o-mini model
   - Created an Azure Container Registry (ACR) for Docker images

2. **Build the Docker Image**:
   - The agent code, system prompts, and dependencies are packaged into a Docker image using `python:3.12-slim` as the base
   - The image is built and pushed to ACR using `az acr build`

3. **Create the Hosted Agent**:
   - The agent is registered in Azure AI Foundry as a "hosted agent"
   - It references the Docker image in ACR
   - Environment variables (project endpoint, model name) are injected at runtime

4. **Start the Container**:
   - The container is started via the Foundry API
   - Foundry manages health checks, networking, and scaling
   - The agent becomes available at an HTTP endpoint

5. **Connect the Web App**:
   - The Flask web app uses the `azure-ai-projects` SDK to send requests to the hosted agent
   - Authentication is handled by Azure Identity (DefaultAzureCredential)

---

## Project File Structure

```
foundry-operational-incident-command/
│
├── main.py                    # The hosted agent — 3-stage AI pipeline
├── instructions.py            # System prompts for all 3 agents
├── scenarios.py               # 5 realistic NHS incident scenarios
├── requirements.txt           # Agent dependencies (azure-ai-agentserver-core)
├── Dockerfile                 # Container definition for deployment
├── agent.yaml                 # Foundry agent manifest
├── .env                       # Environment variables (endpoint, model name)
├── .env.template              # Template for setting up .env
│
├── webapp/                    # Flask web application
│   ├── app.py                 # Flask routes, API, agent invocation logic
│   ├── requirements.txt       # Web app dependencies (flask, azure-ai-projects)
│   ├── templates/             # HTML templates (Jinja2)
│   │   ├── base.html          # Base layout — NHS header, nav, footer
│   │   ├── index.html         # Homepage — persona selection
│   │   ├── dashboard.html     # Persona dashboard — scenarios and report link
│   │   ├── report.html        # Incident report form
│   │   ├── loading.html       # Analysis in-progress — agent progress indicator
│   │   ├── results.html       # Results display — 3 analysis stages
│   │   └── scenarios.html     # All demo scenarios browser
│   └── static/
│       ├── css/app.css        # Custom NHS-branded styles (600+ lines)
│       └── js/app.js          # Client-side JavaScript
│
└── .vscode/                   # VS Code debug configurations
    ├── launch.json            # Debugpy attach configurations
    └── tasks.json             # Agent run and inspector tasks
```

---

## How to Run It

### Prerequisites

- Python 3.10 or higher
- An Azure subscription with:
  - Azure AI Foundry account and project
  - A deployed GPT-4o-mini (or GPT-4o) model
  - Azure Container Registry
- Azure CLI (`az`) installed and logged in

### Setup

1. **Clone the repository** and navigate to the project folder

2. **Create a virtual environment**:
   ```
   python -m venv .venv
   .venv\Scripts\activate      # Windows
   source .venv/bin/activate   # macOS/Linux
   ```

3. **Install dependencies**:
   ```
   pip install -r requirements.txt
   pip install -r webapp/requirements.txt
   ```

4. **Create a `.env` file** from the template:
   ```
   FOUNDRY_PROJECT_ENDPOINT=https://your-account.services.ai.azure.com/api/projects/your-project
   FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-4o-mini
   ```

5. **Run the web application**:
   ```
   cd webapp
   flask run --port 8085
   ```

6. Open `http://127.0.0.1:8085` in your browser

---

## Summary

| Aspect | Detail |
|--------|--------|
| **What it is** | An AI-powered operational incident command tool for NHS hospitals |
| **What it does** | Analyses incident reports and produces structured situation assessments, risk analyses, and action plans |
| **Who it's for** | NHS operations managers, site managers, clinical leads, and Trust executives |
| **What problem it solves** | Reduces the time to produce structured incident analysis from 30-60 minutes to under 1 minute |
| **How it works** | Three AI agents run in sequence, each building on the previous agent's output |
| **What it does NOT do** | It does not provide clinical advice, diagnose patients, or make treatment decisions |
| **Technology** | Microsoft Foundry, Agent Framework SDK, GPT-4o-mini, Flask, NHS.UK Frontend |
| **Deployment** | Docker container hosted on Azure AI Foundry |

---

*This system is for **operational advisory purposes only**. It does not constitute clinical advice. All decisions must be validated by appropriate clinical and operational leaders.*
