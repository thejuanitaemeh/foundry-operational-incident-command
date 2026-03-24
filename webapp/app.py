"""
NHS Operational Incident Command — Web Application

Persona-driven Flask web app that demonstrates the AI-powered multi-agent
incident command workflow deployed on Microsoft Foundry. Four NHS operational
personas each get a tailored experience showing how the tool supports their
specific role during an operational incident.
"""

import os
import uuid

import markdown
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, session, abort

load_dotenv(override=False)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", uuid.uuid4().hex)

# --- Configuration ---
PROJECT_ENDPOINT = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
AGENT_NAME = os.environ.get("FOUNDRY_AGENT_NAME", "nhs-incident-command")

_credential = DefaultAzureCredential()
_project_client = AIProjectClient(
    endpoint=PROJECT_ENDPOINT,
    credential=_credential,
    allow_preview=True,
)

# ---------------------------------------------------------------------------
# Personas — the four NHS roles this tool serves
# ---------------------------------------------------------------------------
PERSONAS = {
    "commander": {
        "id": "commander",
        "title": "Incident Commander",
        "subtitle": "On-Call Manager / Silver Command",
        "tagline": "I need to take control of an escalating situation",
        "description": (
            "You are the designated Incident Commander \u2014 the operational leader "
            "coordinating the hospital\u2019s response. You need rapid situational "
            "awareness, a structured command framework, and a SITREP ready "
            "to brief Gold Command."
        ),
        "colour": "#005eb8",
        "icon_letter": "IC",
        "capabilities": [
            "Instant OPEL-level classification of the incident",
            "Command structure with named role assignments",
            "Prioritised action plan with timeframes",
            "SBAR-format SITREP ready for Gold Command",
            "Communications framework for all stakeholders",
        ],
        "report_guidance": (
            "Describe the situation as you would brief an incoming on-call colleague. "
            "Cover all affected areas, the current response, and what is not working."
        ),
        "report_includes": [
            "Which areas or departments are affected",
            "Current OPEL level if already declared",
            "Actions already taken",
            "Resources requested or deployed",
            "What help you need right now",
        ],
        "report_placeholder": (
            "URGENT SITUATION UPDATE \u2014 [Hospital Name], [Time] GMT\n\n"
            "Multiple departments now under severe pressure. ED at XX% capacity, "
            "XX ambulances queuing. Bed state: XX available across Trust...\n\n"
            "Actions taken so far: Full capacity protocol activated, on-call team called in...\n\n"
            "Request: Immediate operational assessment and command framework."
        ),
        "results_context": (
            "Here is your AI-generated incident command pack. Use the Situation Assessment "
            "to confirm your understanding, the Risk Analysis to identify blind spots, "
            "and the Action Plan as your command framework."
        ),
        "relevant_scenarios": [
            "ed_overcrowding", "it_outage", "winter_pressure",
            "ed_200_percent", "discharge_crisis",
        ],
    },
    "clinical": {
        "id": "clinical",
        "title": "Clinical Lead",
        "subtitle": "ED Consultant / Medical Director",
        "tagline": "I need to assess patient safety risks right now",
        "description": (
            "You are the Clinical Lead responsible for patient safety during "
            "operational pressure. You need to understand which clinical risks "
            "are materialising, what immediate safety actions are required, "
            "and whether to escalate clinically."
        ),
        "colour": "#d5281b",
        "icon_letter": "CL",
        "capabilities": [
            "Patient safety risk assessment with severity ratings",
            "Clinical escalation triggers and thresholds",
            "Immediate safety actions for front-line teams",
            "Staffing risk analysis with mitigation options",
            "12-hour trajectory forecast for clinical capacity",
        ],
        "report_guidance": (
            "Focus on the clinical picture: what are patients experiencing? "
            "Where are the safety gaps? What clinical resources are stretched?"
        ),
        "report_includes": [
            "ED capacity and patient wait times",
            "Patient safety incidents or near-misses",
            "Staffing levels vs establishment",
            "Critical care and ICU bed availability",
            "Any clinical services suspended or diverted",
        ],
        "report_placeholder": (
            "CLINICAL SITUATION UPDATE \u2014 [Hospital Name], [Time] GMT\n\n"
            "ED at XX% capacity with XX patients. Longest wait: XX hours. "
            "XX patients in corridor / overflow areas.\n\n"
            "Staffing: Nursing at XX% establishment. XX consultant covering "
            "resus + majors. Registrar unavailable \u2014 in theatre.\n\n"
            "Safety concerns: [Describe any patient safety issues]"
        ),
        "results_context": (
            "This analysis identifies clinical risks in your incident. Focus on the "
            "Risk Analysis for patient safety concerns, and the Action Plan "
            "for immediate clinical interventions and escalation triggers."
        ),
        "relevant_scenarios": [
            "ed_overcrowding", "ed_200_percent", "winter_pressure",
        ],
    },
    "site-manager": {
        "id": "site-manager",
        "title": "Site & Bed Manager",
        "subtitle": "Flow Coordinator / Capacity Lead",
        "tagline": "I need to unlock patient flow and find capacity",
        "description": (
            "You are the Site Manager responsible for patient flow across the "
            "hospital. You need to understand where the blockages are, which "
            "discharge levers to pull, and how to create capacity before "
            "the system seizes up."
        ),
        "colour": "#007f3b",
        "icon_letter": "SM",
        "capabilities": [
            "Bed state analysis with bottleneck identification",
            "Discharge acceleration plan with specific actions",
            "MFFD breakdown and unblocking steps",
            "Ambulance divert impact assessment",
            "Capacity forecast and escalation triggers",
        ],
        "report_guidance": (
            "Focus on the numbers: beds, patients waiting, discharge blockers. "
            "Where is flow stuck and what is preventing patients moving through the system?"
        ),
        "report_includes": [
            "Bed state \u2014 available and total by ward type",
            "Number of patients waiting in ED for beds",
            "MFFD patients and what they are waiting for",
            "Ambulance handover delays",
            "Discharge lounge and escalation area status",
        ],
        "report_placeholder": (
            "CAPACITY & FLOW UPDATE \u2014 [Hospital Name], [Time] GMT\n\n"
            "Bed state: XX general medical, XX surgical, XX ICU available "
            "out of XX total. Occupancy: XX%.\n\n"
            "ED boarding: XX patients waiting for beds. Longest wait XX hours.\n"
            "MFFD: XX patients \u2014 XX awaiting social care, XX awaiting care home, "
            "XX awaiting rehab.\n\n"
            "Ambulances: XX queuing, handover delays up to XX minutes."
        ),
        "results_context": (
            "This analysis maps your flow blockages and capacity constraints. "
            "The Situation Assessment gives you the numbers at a glance, "
            "and the Action Plan provides specific discharge acceleration and capacity actions."
        ),
        "relevant_scenarios": [
            "discharge_crisis", "ed_overcrowding", "winter_pressure", "ed_200_percent",
        ],
    },
    "executive": {
        "id": "executive",
        "title": "Trust Executive",
        "subtitle": "Gold Command / CEO / COO",
        "tagline": "I need a strategic briefing and decisions framework",
        "description": (
            "You are the executive lead providing Gold Command oversight. "
            "You need a concise strategic briefing, understand the reputational "
            "and regulatory risks, and know which decisions require executive "
            "authority."
        ),
        "colour": "#330072",
        "icon_letter": "GC",
        "capabilities": [
            "Executive summary with key metrics dashboard",
            "Strategic risk register with likelihood and impact",
            "Decisions requiring Gold Command sign-off",
            "External stakeholder communication templates",
            "Mutual aid and regional escalation options",
        ],
        "report_guidance": (
            "Provide the high-level operational picture as you understand it. "
            "Include system-wide impacts and any external factors affecting the Trust."
        ),
        "report_includes": [
            "Overall Trust operational status",
            "Key pressure points and their severity",
            "External factors \u2014 neighbouring Trusts, ambulance service",
            "Actions already taken by Silver Command",
            "Decisions you need AI support to frame",
        ],
        "report_placeholder": (
            "GOLD COMMAND BRIEFING REQUEST \u2014 [Trust Name], [Time] GMT\n\n"
            "Current Trust status: OPEL X declared at XX:XX.\n"
            "Key pressure points: [ED / Beds / Staffing / IT / Infection]\n\n"
            "Silver Command actions to date: [Summary]\n\n"
            "External context: [Neighbouring trusts, ambulance service, "
            "ICB involvement, media interest]\n\n"
            "Decisions for Gold: [What requires executive authority]"
        ),
        "results_context": (
            "This is your Gold Command briefing pack. The Situation Assessment "
            "gives strategic oversight, the Risk Analysis highlights decisions "
            "requiring executive authority, and the Action Plan includes "
            "external communication frameworks."
        ),
        "relevant_scenarios": [
            "ed_overcrowding", "it_outage", "winter_pressure",
            "ed_200_percent", "discharge_crisis",
        ],
    },
}

# ---------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------
SCENARIOS = {
    "ed_overcrowding": {
        "title": "ED Overcrowding",
        "subtitle": "City General Hospital \u2014 187% ED capacity",
        "opel": 4,
        "category": "Emergency Department",
        "text": (
            "URGENT SITUATION UPDATE \u2014 City General Hospital, 14:30 GMT\n\n"
            "The Emergency Department is now operating at 187% capacity. We have 94 patients "
            "in a department designed for 50. There are currently 11 ambulances queuing outside "
            "with handover delays exceeding 45 minutes for 8 of them. Two ambulances have been "
            "waiting over 90 minutes.\n\n"
            "Bed state: 3 general medical beds available across the Trust (of 420 total). "
            "ICU is at full capacity with 0 beds available. Surgical beds: 2 available.\n\n"
            "Staffing: ED nursing at 72% of establishment \u2014 3 nurses called in sick, agency "
            "cover only partially filled. One ED consultant covering resus and majors. "
            "Medical registrar on call is currently in theatre assisting emergency surgery.\n\n"
            "We have 14 patients medically fit for discharge but awaiting social care packages "
            "or care home placements. 6 of these have been waiting over 72 hours.\n\n"
            "Ambulance service has flagged they are considering divert. The local system "
            "is already under significant pressure with neighbouring trusts also reporting "
            "high occupancy.\n\n"
            "Request immediate operational support and guidance."
        ),
    },
    "it_outage": {
        "title": "Major IT Outage",
        "subtitle": "Riverside NHS Trust \u2014 EPR system down",
        "opel": 3,
        "category": "Infrastructure",
        "text": (
            "CRITICAL INFRASTRUCTURE UPDATE \u2014 Riverside NHS Trust, 09:15 GMT\n\n"
            "Major IT outage affecting clinical systems Trust-wide since 08:45. "
            "Electronic patient record (EPR) system is down. Pathology results system "
            "is intermittent. PACS (imaging) is currently accessible but performance "
            "is severely degraded.\n\n"
            "Impact: All departments have reverted to paper-based processes. "
            "Pharmacy cannot access electronic prescribing \u2014 using emergency drug "
            "charts. Blood bank is operating manual crossmatch protocols.\n\n"
            "IT team has identified the issue as a storage array failure in the main "
            "data centre. Estimated time to restore: unknown, but minimum 4-6 hours "
            "if hardware replacement is needed.\n\n"
            "ED is continuing to operate but triage is slower. Outpatient clinics are "
            "being assessed \u2014 some may need to be cancelled. Elective surgery list "
            "for today (12 cases) is under review.\n\n"
            "Staffing is at normal levels. Bed state: 89% occupancy, 46 beds available.\n\n"
            "Business continuity plans have been activated. Request operational "
            "coordination support."
        ),
    },
    "winter_pressure": {
        "title": "Winter Pressure",
        "subtitle": "Valley District Hospital \u2014 97% occupancy + norovirus",
        "opel": 3,
        "category": "Seasonal Pressure",
        "text": (
            "DAILY SITREP UPDATE \u2014 Valley District Hospital, 07:00 GMT\n\n"
            "Overnight bed state: 97.2% occupancy. 12 beds available Trust-wide "
            "(8 medical, 2 surgical, 2 paediatric). No ICU beds available \u2014 "
            "1 patient awaiting step-down but no ward bed.\n\n"
            "ED overnight: 127 attendances (usual average 95). 23 patients currently "
            "waiting for beds in ED \u2014 7 have been in ED for over 8 hours. "
            "4-hour performance: 61%.\n\n"
            "Staffing crisis: Nursing sickness rate across Trust at 14% (usual 5%). "
            "Suspected norovirus outbreak on Ward 7 (medical) \u2014 4 staff and 6 patients "
            "affected. Ward 7 is now closed to new admissions. Deep clean scheduled.\n\n"
            "Additional pressures:\n"
            "- Flu admissions up 40% week-on-week\n"
            "- 22 patients medically fit for discharge (MFFD) \u2014 9 awaiting social care, "
            "8 awaiting care home placement, 5 awaiting community rehab\n"
            "- Neighbouring trust (Greenfield General) has declared OPEL 4 and is "
            "diverting ambulances to us\n"
            "- Elective cancellation rate this week: 23%\n\n"
            "Medical Director has requested immediate operational assessment and "
            "recommendation on whether to escalate to OPEL 4."
        ),
    },
    "ed_200_percent": {
        "title": "ED at 200%",
        "subtitle": "Metro University Hospital \u2014 Major RTC + overflow",
        "opel": 4,
        "category": "Emergency Department",
        "text": (
            "FLASH UPDATE \u2014 Metro University Hospital, 22:00 GMT (Saturday night)\n\n"
            "ED now at 203% capacity following major RTC (road traffic collision) "
            "involving a bus. 15 casualties brought in over 30 minutes, 3 with "
            "major trauma (1 P1, 2 P2). Trauma team activated.\n\n"
            "Pre-existing pressure: ED was already at 160% before the incident. "
            "We now have 102 patients in a 50-capacity department.\n\n"
            "Bed state: ZERO general beds available. ICU: 1 bed (being held for "
            "trauma P1 patient). All escalation areas open including discharge "
            "lounge being used as overflow.\n\n"
            "Staffing: Weekend skeleton staffing. ED has 2 consultants (1 now "
            "dedicated to trauma), 3 registrars, 8 nurses (establishment = 14). "
            "On-call surgical team called in. Anaesthetics team in theatre.\n\n"
            "Ambulance service has declared a temporary divert for all Category 3 "
            "and 4 calls. 6 ambulances currently unable to offload.\n\n"
            "This is a declared major incident at departmental level. Requesting "
            "Trust-wide response and potential external mutual aid.\n\n"
            "IMMEDIATE ACTIONS ALREADY TAKEN:\n"
            "- Full capacity protocol activated\n"
            "- On-call managers called in\n"
            "- Surgical registrar asked to support ED\n"
            "- Hospital at Night coordinator notified"
        ),
    },
    "discharge_crisis": {
        "title": "Discharge Crisis",
        "subtitle": "Meadowbrook Community Hospital \u2014 32% MFFD rate",
        "opel": 3,
        "category": "Patient Flow",
        "text": (
            "OPERATIONAL UPDATE \u2014 Meadowbrook Community Hospital, 10:00 GMT\n\n"
            "We are experiencing a severe discharge flow blockage that is now "
            "affecting acute admissions across the wider system.\n\n"
            "Current position:\n"
            "- 38 patients medically fit for discharge (MFFD) out of 120 beds (32%)\n"
            "- Average wait for social care package: 11 days (target: 3 days)\n"
            "- 12 patients waiting for residential/nursing home placement \u2014 "
            "3 homes in the area have closed to admissions due to staffing\n"
            "- 8 patients awaiting community rehabilitation team assessment \u2014 "
            "team has 2-week backlog\n"
            "- 6 patients with no criteria to reside but family disputes delaying "
            "discharge\n\n"
            "Impact on acute Trust:\n"
            "- City General (our acute partner) is unable to transfer patients to us "
            "for step-down care \u2014 they report 14 patients waiting for transfer\n"
            "- System-wide bed occupancy: 96.8%\n\n"
            "Staffing: Discharge coordination team is at 60% \u2014 2 of 5 coordinators "
            "on long-term sick. Social work team embedded in hospital has 1 of 3 "
            "posts filled.\n\n"
            "Local authority partners have been notified. Weekly discharge meeting "
            "escalated to daily. ICB requested to intervene with care home capacity.\n\n"
            "Requesting operational assessment and action plan to unlock flow."
        ),
    },
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _invoke_agent(input_text: str) -> dict:
    openai_client = _project_client.get_openai_client()
    conv = openai_client.conversations.create()
    try:
        openai_client.conversations.items.create(
            conversation_id=conv.id,
            items=[{"type": "message", "role": "user", "content": input_text}],
        )
        response = openai_client.responses.create(
            conversation=conv.id,
            extra_body={"agent_reference": {"name": AGENT_NAME, "type": "agent_reference"}},
        )
        return response.model_dump()
    finally:
        openai_client.conversations.delete(conversation_id=conv.id)


def _parse_agent_outputs(response: dict) -> list[dict]:
    stages = [
        {"name": "Situation Assessment", "icon": "search", "content": ""},
        {"name": "Impact & Risk Analysis", "icon": "warning", "content": ""},
        {"name": "Action & Coordination", "icon": "clipboard", "content": ""},
    ]
    outputs = response.get("output", [])
    for i, output in enumerate(outputs):
        if i < len(stages):
            content_parts = output.get("content", [])
            raw_text = ""
            for part in content_parts:
                if part.get("type") == "output_text":
                    raw_text += part.get("text", "")
            stages[i]["content"] = raw_text
            stages[i]["content_html"] = markdown.markdown(
                raw_text, extensions=["tables", "fenced_code"]
            )
    return stages


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
VALID_PERSONAS = set(PERSONAS.keys())


@app.route("/")
def index():
    return render_template("index.html", personas=PERSONAS)


@app.route("/<persona_id>")
def persona_dashboard(persona_id):
    if persona_id not in VALID_PERSONAS:
        abort(404)
    persona = PERSONAS[persona_id]
    relevant = {k: SCENARIOS[k] for k in persona["relevant_scenarios"] if k in SCENARIOS}
    return render_template("dashboard.html", persona=persona, scenarios=relevant, personas=PERSONAS)


@app.route("/<persona_id>/report", methods=["GET"])
def persona_report(persona_id):
    if persona_id not in VALID_PERSONAS:
        abort(404)
    persona = PERSONAS[persona_id]
    relevant = {k: SCENARIOS[k] for k in persona["relevant_scenarios"] if k in SCENARIOS}
    return render_template("report.html", persona=persona, scenarios=relevant, personas=PERSONAS)


@app.route("/analyse", methods=["POST"])
def analyse():
    incident_text = request.form.get("incident_text", "").strip()
    scenario_key = request.form.get("scenario_key", "")
    persona_id = request.form.get("persona_id", "commander")

    if persona_id not in VALID_PERSONAS:
        persona_id = "commander"
    persona = PERSONAS[persona_id]

    if scenario_key and scenario_key in SCENARIOS:
        incident_text = SCENARIOS[scenario_key]["text"]
        title = SCENARIOS[scenario_key]["title"]
    elif incident_text:
        first_line = incident_text.split("\n")[0]
        title = first_line[:80] if len(first_line) > 0 else "Incident Report"
    else:
        relevant = {k: SCENARIOS[k] for k in persona["relevant_scenarios"] if k in SCENARIOS}
        return render_template(
            "report.html", persona=persona, scenarios=relevant,
            personas=PERSONAS, error="Please enter an incident report.",
        )

    analysis_id = uuid.uuid4().hex[:12]
    session[f"analysis_{analysis_id}"] = {
        "text": incident_text,
        "title": title,
        "persona_id": persona_id,
    }

    return render_template(
        "loading.html",
        analysis_id=analysis_id,
        title=title,
        incident_text=incident_text,
        persona=persona,
        personas=PERSONAS,
    )


@app.route("/api/analyse", methods=["POST"])
def api_analyse():
    data = request.get_json(silent=True) or {}
    incident_text = data.get("incident_text", "")
    if not incident_text:
        return jsonify({"error": "No incident text provided"}), 400

    try:
        response = _invoke_agent(incident_text)
        stages = _parse_agent_outputs(response)
        return jsonify({"stages": stages, "raw": response})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502


@app.route("/results/<analysis_id>")
def results(analysis_id):
    stored = session.get(f"analysis_{analysis_id}", {})
    persona_id = stored.get("persona_id", "commander")
    if persona_id not in VALID_PERSONAS:
        persona_id = "commander"
    persona = PERSONAS[persona_id]
    return render_template(
        "results.html", analysis_id=analysis_id, persona=persona, personas=PERSONAS
    )


@app.route("/scenarios")
def scenarios_page():
    return render_template("scenarios.html", scenarios=SCENARIOS, personas=PERSONAS)


if __name__ == "__main__":
    app.run(debug=True, port=8085)
