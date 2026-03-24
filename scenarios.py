"""
Mock incident scenarios for testing the NHS Operational Incident Command Agent.

These scenarios simulate realistic NHS operational incidents without real patient data.
Use them to test the multi-agent workflow end-to-end via the /responses endpoint.

Usage (after starting the agent server):

    import httpx, json
    from scenarios import SCENARIOS

    for name, scenario in SCENARIOS.items():
        resp = httpx.post(
            "http://localhost:8088/responses",
            json={"input": scenario},
        )
        print(f"--- {name} ---")
        print(json.dumps(resp.json(), indent=2))
"""

# ---------------------------------------------------------------------------
# Scenario 1 — ED overcrowding with ambulance handover delays
# ---------------------------------------------------------------------------
ED_OVERCROWDING = (
    "URGENT SITUATION UPDATE — City General Hospital, 14:30 GMT\n"
    "\n"
    "The Emergency Department is now operating at 187% capacity. We have 94 patients "
    "in a department designed for 50. There are currently 11 ambulances queuing outside "
    "with handover delays exceeding 45 minutes for 8 of them. Two ambulances have been "
    "waiting over 90 minutes.\n"
    "\n"
    "Bed state: 3 general medical beds available across the Trust (of 420 total). "
    "ICU is at full capacity with 0 beds available. Surgical beds: 2 available.\n"
    "\n"
    "Staffing: ED nursing at 72% of establishment — 3 nurses called in sick, agency "
    "cover only partially filled. One ED consultant covering resus and majors. "
    "Medical registrar on call is currently in theatre assisting emergency surgery.\n"
    "\n"
    "We have 14 patients medically fit for discharge but awaiting social care packages "
    "or care home placements. 6 of these have been waiting over 72 hours.\n"
    "\n"
    "Ambulance service has flagged they are considering divert. The local system "
    "is already under significant pressure with neighbouring trusts also reporting "
    "high occupancy.\n"
    "\n"
    "Request immediate operational support and guidance."
)

# ---------------------------------------------------------------------------
# Scenario 2 — Major IT outage affecting clinical systems
# ---------------------------------------------------------------------------
IT_OUTAGE = (
    "CRITICAL INFRASTRUCTURE UPDATE — Riverside NHS Trust, 09:15 GMT\n"
    "\n"
    "Major IT outage affecting clinical systems Trust-wide since 08:45. "
    "Electronic patient record (EPR) system is down. Pathology results system "
    "is intermittent. PACS (imaging) is currently accessible but performance "
    "is severely degraded.\n"
    "\n"
    "Impact: All departments have reverted to paper-based processes. "
    "Pharmacy cannot access electronic prescribing — using emergency drug "
    "charts. Blood bank is operating manual crossmatch protocols.\n"
    "\n"
    "IT team has identified the issue as a storage array failure in the main "
    "data centre. Estimated time to restore: unknown, but minimum 4-6 hours "
    "if hardware replacement is needed.\n"
    "\n"
    "ED is continuing to operate but triage is slower. Outpatient clinics are "
    "being assessed — some may need to be cancelled. Elective surgery list "
    "for today (12 cases) is under review.\n"
    "\n"
    "Staffing is at normal levels. Bed state: 89% occupancy, 46 beds available.\n"
    "\n"
    "Business continuity plans have been activated. Request operational "
    "coordination support."
)

# ---------------------------------------------------------------------------
# Scenario 3 — Winter pressure with staffing crisis
# ---------------------------------------------------------------------------
WINTER_PRESSURE = (
    "DAILY SITREP UPDATE — Valley District Hospital, 07:00 GMT\n"
    "\n"
    "Overnight bed state: 97.2% occupancy. 12 beds available Trust-wide "
    "(8 medical, 2 surgical, 2 paediatric). No ICU beds available — "
    "1 patient awaiting step-down but no ward bed.\n"
    "\n"
    "ED overnight: 127 attendances (usual average 95). 23 patients currently "
    "waiting for beds in ED — 7 have been in ED for over 8 hours. "
    "4-hour performance: 61%.\n"
    "\n"
    "Staffing crisis: Nursing sickness rate across Trust at 14% (usual 5%). "
    "Suspected norovirus outbreak on Ward 7 (medical) — 4 staff and 6 patients "
    "affected. Ward 7 is now closed to new admissions. Deep clean scheduled.\n"
    "\n"
    "Additional pressures:\n"
    "- Flu admissions up 40% week-on-week\n"
    "- 22 patients medically fit for discharge (MFFD) — 9 awaiting social care, "
    "8 awaiting care home placement, 5 awaiting community rehab\n"
    "- Neighbouring trust (Greenfield General) has declared OPEL 4 and is "
    "diverting ambulances to us\n"
    "- Elective cancellation rate this week: 23%\n"
    "\n"
    "Medical Director has requested immediate operational assessment and "
    "recommendation on whether to escalate to OPEL 4."
)

# ---------------------------------------------------------------------------
# Scenario 4 — ED at 200% (extreme stress test)
# ---------------------------------------------------------------------------
ED_200_PERCENT = (
    "FLASH UPDATE — Metro University Hospital, 22:00 GMT (Saturday night)\n"
    "\n"
    "ED now at 203% capacity following major RTC (road traffic collision) "
    "involving a bus. 15 casualties brought in over 30 minutes, 3 with "
    "major trauma (1 P1, 2 P2). Trauma team activated.\n"
    "\n"
    "Pre-existing pressure: ED was already at 160% before the incident. "
    "We now have 102 patients in a 50-capacity department.\n"
    "\n"
    "Bed state: ZERO general beds available. ICU: 1 bed (being held for "
    "trauma P1 patient). All escalation areas open including discharge "
    "lounge being used as overflow.\n"
    "\n"
    "Staffing: Weekend skeleton staffing. ED has 2 consultants (1 now "
    "dedicated to trauma), 3 registrars, 8 nurses (establishment = 14). "
    "On-call surgical team called in. Anaesthetics team in theatre.\n"
    "\n"
    "Ambulance service has declared a temporary divert for all Category 3 "
    "and 4 calls. 6 ambulances currently unable to offload.\n"
    "\n"
    "This is a declared major incident at departmental level. Requesting "
    "Trust-wide response and potential external mutual aid.\n"
    "\n"
    "IMMEDIATE ACTIONS ALREADY TAKEN:\n"
    "- Full capacity protocol activated\n"
    "- On-call managers called in\n"
    "- Surgical registrar asked to support ED\n"
    "- Hospital at Night coordinator notified"
)

# ---------------------------------------------------------------------------
# Scenario 5 — Delayed discharges causing flow blockage
# ---------------------------------------------------------------------------
DISCHARGE_CRISIS = (
    "OPERATIONAL UPDATE — Meadowbrook Community Hospital, 10:00 GMT\n"
    "\n"
    "We are experiencing a severe discharge flow blockage that is now "
    "affecting acute admissions across the wider system.\n"
    "\n"
    "Current position:\n"
    "- 38 patients medically fit for discharge (MFFD) out of 120 beds (32%)\n"
    "- Average wait for social care package: 11 days (target: 3 days)\n"
    "- 12 patients waiting for residential/nursing home placement — "
    "3 homes in the area have closed to admissions due to staffing\n"
    "- 8 patients awaiting community rehabilitation team assessment — "
    "team has 2-week backlog\n"
    "- 6 patients with no criteria to reside but family disputes delaying discharge\n"
    "\n"
    "Impact on acute Trust:\n"
    "- City General (our acute partner) is unable to transfer patients to us "
    "for step-down care — they report 14 patients waiting for transfer\n"
    "- System-wide bed occupancy: 96.8%\n"
    "\n"
    "Staffing: Discharge coordination team is at 60% — 2 of 5 coordinators "
    "on long-term sick. Social work team embedded in hospital has 1 of 3 posts filled.\n"
    "\n"
    "Local authority partners have been notified. Weekly discharge meeting "
    "escalated to daily. ICB requested to intervene with care home capacity.\n"
    "\n"
    "Requesting operational assessment and action plan to unlock flow."
)


# Convenience dictionary for programmatic access
SCENARIOS = {
    "ed_overcrowding": ED_OVERCROWDING,
    "it_outage": IT_OUTAGE,
    "winter_pressure": WINTER_PRESSURE,
    "ed_200_percent": ED_200_PERCENT,
    "discharge_crisis": DISCHARGE_CRISIS,
}
