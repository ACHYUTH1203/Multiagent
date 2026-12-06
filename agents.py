# import json
# from typing import Dict, Any
# from state import AgentState, AgentFinding, DebateTurn, FinalReport
# from llm import get_agent_prompt, llm
# from langchain_core.messages import SystemMessage, HumanMessage

# def _parse_json_payload(content_str: str) -> Dict[str, Any]:
#     """Extracts and parses JSON from plain or markdown-fenced model output."""
#     cleaned = content_str.strip()
#     if "```json" in cleaned:
#         cleaned = cleaned.split("```json", 1)[1].split("```", 1)[0].strip()
#     elif "```" in cleaned:
#         cleaned = cleaned.split("```", 1)[1].split("```", 1)[0].strip()
#     return json.loads(cleaned)


# def run_detection_agent(
#     agent_key: str,
#     raw_input: Dict[str, Any],
#     extra_instruction: str = None,
# ) -> AgentFinding:
#     """Executes structured analysis for a detection agent using Gemini."""
#     system_instruction = get_agent_prompt(
#         agent_type=agent_key,
#         custom_instruction=extra_instruction,
#     )

#     structured_llm = llm.with_structured_output(AgentFinding)
#     messages = [
#         SystemMessage(content=system_instruction),
#         HumanMessage(
#             content=(
#                 "Analyze the following security event payload:\n"
#                 f"{json.dumps(raw_input, indent=2)}"
#             )
#         ),
#     ]

#     try:
#         finding: AgentFinding = structured_llm.invoke(messages)
#         if not finding.agent_name:
#             finding.agent_name = f"{agent_key.capitalize()} Agent"
#         return finding
#     except Exception as structured_err:
#         # Fallback to plain text JSON/heuristic parsing if structured output fails
#         try:
#             fallback_messages = [
#                 SystemMessage(content=system_instruction),
#                 HumanMessage(
#                     content=(
#                         "Analyze the following security event payload and respond ONLY with "
#                         "valid JSON containing keys: agent_name, detected, attack_type, "
#                         "sub_type, confidence, evidence, reasoning.\n"
#                         f"{json.dumps(raw_input, indent=2)}"
#                     )
#                 ),
#             ]
#             response = llm.invoke(fallback_messages)
#             content_str = str(response.content)
#             data = _parse_json_payload(content_str)
#             return AgentFinding(
#                 agent_name=data.get("agent_name", f"{agent_key.capitalize()} Agent"),
#                 detected=bool(data.get("detected", False)),
#                 attack_type=data.get("attack_type", "None"),
#                 sub_type=data.get("sub_type", "None"),
#                 confidence=float(data.get("confidence", 0.0)),
#                 evidence=data.get("evidence", []),
#                 reasoning=data.get("reasoning", "Analyzed via Gemini fallback."),
#             )
#         except Exception:
#             return AgentFinding(
#                 agent_name=f"{agent_key.capitalize()} Agent",
#                 detected=False,
#                 attack_type="None",
#                 sub_type="None",
#                 confidence=0.0,
#                 evidence=[],
#                 reasoning=f"Agent execution fallback: {str(structured_err)}",
#             )


# # --- LangGraph Node Functions ---

# def detection_node(agent_key: str):
#     def node(state: AgentState) -> Dict[str, Any]:
#         extra_rule = (
#             "Be strict on suspicious indicators. Map detected activity to MITRE ATT&CK if found."
#         )
#         finding = run_detection_agent(
#             agent_key,
#             state["raw_input"],
#             extra_instruction=extra_rule,
#         )
#         evidence = finding.evidence if finding.detected else []
#         return {
#             "detection_findings": {agent_key: finding},
#             "consolidated_evidence": evidence,
#         }

#     return node


# def moderator_node(state: AgentState) -> Dict[str, Any]:
#     findings = state["detection_findings"]
#     active_threats = [f for f in findings.values() if f.detected]

#     summary = f"Moderator evaluated {len(findings)} agent reports. "
#     summary += f"Found {len(active_threats)} active threat detection(s): "
#     summary += ", ".join(
#         [f"{f.agent_name} ({f.attack_type}/{f.sub_type})" for f in active_threats]
#     )

#     return {"moderator_summary": summary}


# def debate_node(state: AgentState) -> Dict[str, Any]:
#     current_round = state.get("debate_round", 1)
#     findings = state["detection_findings"]

#     turns = []
#     for _, finding in findings.items():
#         if finding.detected:
#             turns.append(
#                 DebateTurn(
#                     turn_number=current_round,
#                     agent_name=finding.agent_name,
#                     argument=(
#                         f"Round {current_round}: Confirming detection of {finding.sub_type} "
#                         f"based on evidence: {', '.join(finding.evidence)}"
#                     ),
#                     agrees_with_consensus=True,
#                     counter_evidence=[],
#                 )
#             )

#     return {
#         "debate_history": turns,
#         "debate_round": current_round + 1,
#     }


# def judge_node(state: AgentState) -> Dict[str, Any]:
#     system_instruction = get_agent_prompt(
#         agent_type="judge",
#         custom_instruction="Prioritize high-confidence threats. Construct a chronological attack sequence.",
#     )

#     structured_llm = llm.with_structured_output(FinalReport)
#     payload_summary = {
#         "moderator_summary": state.get("moderator_summary"),
#         "findings": {k: v.model_dump() for k, v in state["detection_findings"].items()},
#         "debate_history": [d.model_dump() for d in state.get("debate_history", [])],
#     }

#     messages = [
#         SystemMessage(content=system_instruction),
#         HumanMessage(
#             content=(
#                 "Synthesize this evaluation data into a Final Incident Report:\n"
#                 f"{json.dumps(payload_summary, indent=2)}"
#             )
#         ),
#     ]

#     try:
#         report: FinalReport = structured_llm.invoke(messages)
#     except Exception:
#         active = [f for f in state["detection_findings"].values() if f.detected]
#         primary = max(active, key=lambda x: x.confidence) if active else None

#         report = FinalReport(
#             atk_type=primary.attack_type if primary else "None",
#             sub_type=primary.sub_type if primary else "None",
#             mitre_technique=(
#                 primary.mitre_technique.technique_id
#                 if primary and primary.mitre_technique
#                 else "N/A"
#             ),
#             evidence=state.get("consolidated_evidence", []),
#             reasoning=primary.reasoning if primary else "No threats detected.",
#             atk_chain=(
#                 [f"{f.agent_name}: {f.sub_type}" for f in active]
#                 if active
#                 else ["Normal Operation"]
#             ),
#         )

#     return {"final_report": report}

import json
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from state import AgentState, AgentFinding, DebateTurn, JudgeQuestion, FinalReport
from llm import get_agent_prompt, llm
from url_fetcher import fetch_url_assets


class JudgeDecision(BaseModel):
    should_reinvestigate: bool = Field(
        default=False,
        description="True if ambiguous findings exist and another reinvestigation round (up to max 2) is warranted",
    )
    target_agents: List[str] = Field(
        default_factory=list,
        description="Agent keys to question again: phishing, malware, network, exploitation, credential",
    )
    questions: List[str] = Field(
        default_factory=list,
        description="Specific probing questions for each target agent",
    )
    final_report: FinalReport = Field(
        description="Final or interim synthesized incident report"
    )


def _parse_json_payload(content_str: str) -> Dict[str, Any]:
    cleaned = content_str.strip()
    if "```json" in cleaned:
        cleaned = cleaned.split("```json", 1)[1].split("```", 1)[0].strip()
    elif "```" in cleaned:
        cleaned = cleaned.split("```", 1)[1].split("```", 1)[0].strip()
    return json.loads(cleaned)


def _build_agent_payload(agent_key: str, state: AgentState) -> Dict[str, Any]:
    raw = state.get("raw_input", {})
    assets = state.get("url_assets", {})

    base: Dict[str, Any] = {
        "target_url": raw.get("url", ""),
        "url_fetch_meta": {
            "fetch_success": assets.get("fetch_success", False),
            "status_code": assets.get("status_code"),
            "error": assets.get("error"),
        },
        "reinvestigation_round": state.get("reinvestigation_count", 0),
    }

    if agent_key == "phishing":
        base["phishing_text_or_message"] = raw.get("phishing_text", "") or raw.get("email", "")
        base["website_visible_text"] = assets.get("page_text", "")
        base["external_links"] = assets.get("external_links", [])
    elif agent_key == "malware":
        base["malware_csv"] = raw.get("malware_csv", "")
        base["file_or_script_input"] = raw.get("file_input", "") or raw.get("file_hash", "")
        base["html"] = assets.get("html", "")[:8000]
        base["css"] = assets.get("css", "")[:4000]
        base["javascript"] = assets.get("javascript", "")[:10000]
    elif agent_key == "network":
        base["network_traffic"] = raw.get("network_traffic", "") or raw.get("network_logs", "")
    elif agent_key == "exploitation":
        base["exploitation_csv"] = raw.get("exploitation_csv", "")
        base["web_payload_input"] = raw.get("web_input", "") or raw.get("web_logs", "")
        base["html"] = assets.get("html", "")[:8000]
        base["css"] = assets.get("css", "")[:4000]
        base["javascript"] = assets.get("javascript", "")[:8000]
        base["forms_and_inputs"] = assets.get("forms_and_inputs", [])
    elif agent_key == "credential":
        base["credential_logs_input"] = raw.get("credential_input", "") or raw.get("system_logs", "")
        base["html"] = assets.get("html", "")[:8000]
        base["css"] = assets.get("css", "")[:4000]
        base["javascript"] = assets.get("javascript", "")[:10000]
        base["forms_and_inputs"] = assets.get("forms_and_inputs", [])

    relevant_qs = [
        q.question
        for q in state.get("judge_questions", [])
        if q.target_agent.lower() == agent_key.lower()
    ]
    if relevant_qs:
        base["judge_questions_to_address"] = relevant_qs

    return base


def run_detection_agent(
    agent_key: str,
    payload: Dict[str, Any],
    extra_instruction: str = None,
) -> AgentFinding:
    system_instruction = get_agent_prompt(
        agent_type=agent_key,
        custom_instruction=extra_instruction,
    )
    structured_llm = llm.with_structured_output(AgentFinding)
    messages = [
        SystemMessage(content=system_instruction),
        HumanMessage(
            content=(
                "Analyze the following security input and return a structured AgentFinding:\n"
                + json.dumps(payload, indent=2)
            )
        ),
    ]
    try:
        finding: AgentFinding = structured_llm.invoke(messages)
        if not finding.agent_name:
            finding.agent_name = f"{agent_key.capitalize()} Agent"
        return finding
    except Exception:
        try:
            fallback_messages = [
                SystemMessage(content=system_instruction),
                HumanMessage(
                    content=(
                        "Respond ONLY with valid JSON containing keys: agent_name, detected, "
                        "attack_type, sub_type, confidence, evidence, reasoning, "
                        "needs_clarification, ambiguity_notes.\n"
                        + json.dumps(payload, indent=2)
                    )
                ),
            ]
            response = llm.invoke(fallback_messages)
            data = _parse_json_payload(str(response.content))
            return AgentFinding(
                agent_name=data.get("agent_name", f"{agent_key.capitalize()} Agent"),
                detected=bool(data.get("detected", False)),
                attack_type=data.get("attack_type", "None"),
                sub_type=data.get("sub_type", "None"),
                confidence=float(data.get("confidence", 0.0)),
                evidence=data.get("evidence", []),
                reasoning=data.get("reasoning", "Analyzed via fallback parser."),
                needs_clarification=bool(data.get("needs_clarification", False)),
                ambiguity_notes=data.get("ambiguity_notes", ""),
            )
        except Exception as err:
            return AgentFinding(
                agent_name=f"{agent_key.capitalize()} Agent",
                detected=False,
                attack_type="None",
                sub_type="None",
                confidence=0.0,
                evidence=[],
                reasoning=f"Agent execution fallback: {err}",
            )


def url_ingestion_node(state: AgentState) -> Dict[str, Any]:
    raw = state.get("raw_input", {})
    url = (raw.get("url") or "").strip()
    if not url:
        return {"url_assets": {"url": "", "fetch_success": False}}
    return {"url_assets": fetch_url_assets(url)}


def detection_node(agent_key: str):
    def node(state: AgentState) -> Dict[str, Any]:
        payload = _build_agent_payload(agent_key, state)
        extra = (
            "Provide a clear detected boolean verdict (true/false), specific sub_type, "
            "concrete evidence, and set needs_clarification=true if signals are ambiguous."
        )
        finding = run_detection_agent(agent_key, payload, extra_instruction=extra)
        return {
            "detection_findings": {agent_key: finding},
            "consolidated_evidence": finding.evidence if finding.detected else [],
        }

    return node


def debate_node(state: AgentState) -> Dict[str, Any]:
    current_round = state.get("debate_round", 1)
    findings = state.get("detection_findings", {})
    turns: List[DebateTurn] = []

    for _, finding in findings.items():
        if finding.detected or finding.needs_clarification:
            turns.append(
                DebateTurn(
                    turn_number=current_round,
                    agent_name=finding.agent_name,
                    argument=(
                        f"Round {current_round}: verdict={finding.detected}, "
                        f"sub_type={finding.sub_type}, confidence={finding.confidence:.2f}. "
                        f"Evidence: {'; '.join(finding.evidence) if finding.evidence else 'None'}. "
                        f"{finding.ambiguity_notes}"
                    ).strip(),
                    agrees_with_consensus=not finding.needs_clarification,
                    counter_evidence=[],
                )
            )

    return {
        "debate_history": turns,
        "debate_round": current_round + 1,
    }


def moderator_node(state: AgentState) -> Dict[str, Any]:
    findings = state.get("detection_findings", {})
    active = [f for f in findings.values() if f.detected]
    ambiguous = [f for f in findings.values() if f.needs_clarification]

    summary = (
        f"Moderator shared findings across {len(findings)} agents: "
        f"{len(active)} positive threat detections "
        f"({', '.join(f'{f.agent_name}:{f.sub_type}' for f in active) or 'None'}); "
        f"{len(ambiguous)} ambiguous item(s) flagged for Judge scrutiny."
    )
    return {"moderator_summary": summary}


def judge_node(state: AgentState) -> Dict[str, Any]:
    reinvest_count = state.get("reinvestigation_count", 0)
    max_reinvest = state.get("max_reinvestigations", 2)
    can_reinvestigate = reinvest_count < max_reinvest

    system_instruction = get_agent_prompt(
        agent_type="judge",
        custom_instruction=(
            f"Current reinvestigation iteration: {reinvest_count}/{max_reinvest}. "
            f"Can reinvestigate: {can_reinvestigate}. "
            "If there is any ambiguity, conflicting evidence, or low-confidence anomaly and can_reinvestigate is True, "
            "set should_reinvestigate=True and list target_agents and specific questions so they re-examine the same input. "
            "Otherwise set should_reinvestigate=False and deliver a clear, comprehensive FinalReport."
        ),
    )

    structured_llm = llm.with_structured_output(JudgeDecision)
    summary_payload = {
        "moderator_summary": state.get("moderator_summary", ""),
        "findings": {k: v.model_dump() for k, v in state.get("detection_findings", {}).items()},
        "debate_history": [d.model_dump() for d in state.get("debate_history", [])],
        "reinvestigation_count": reinvest_count,
        "max_reinvestigations": max_reinvest,
    }

    try:
        decision: JudgeDecision = structured_llm.invoke([
            SystemMessage(content=system_instruction),
            HumanMessage(content="Evaluate state:\n" + json.dumps(summary_payload, indent=2)),
        ])
    except Exception:
        active = [f for f in state.get("detection_findings", {}).values() if f.detected]
        primary = max(active, key=lambda x: x.confidence) if active else None
        decision = JudgeDecision(
            should_reinvestigate=False,
            target_agents=[],
            questions=[],
            final_report=FinalReport(
                atk_type=primary.attack_type if primary else "None",
                sub_type=primary.sub_type if primary else "None",
                mitre_technique=(
                    primary.mitre_technique.technique_id
                    if primary and primary.mitre_technique
                    else "N/A"
                ),
                evidence=state.get("consolidated_evidence", []),
                reasoning=primary.reasoning if primary else "No threats confirmed.",
                atk_chain=[f"{f.agent_name}: {f.sub_type}" for f in active] or ["Normal Operation"],
            ),
        )

    if decision.should_reinvestigate and can_reinvestigate and decision.target_agents:
        valid_keys = {"phishing", "malware", "network", "exploitation", "credential"}
        targets = [t.lower().strip() for t in decision.target_agents if t.lower().strip() in valid_keys]
        if targets:
            new_questions = [
                JudgeQuestion(
                    target_agent=targets[i % len(targets)],
                    question=q,
                    round_number=reinvest_count + 1,
                )
                for i, q in enumerate(decision.questions or ["Re-verify ambiguity with strict evidence check."])
            ]
            return {
                "judge_questions": new_questions,
                "reinvestigation_count": reinvest_count + 1,
                "pending_reinvestigations": targets,
                "final_report": decision.final_report,
            }

    return {
        "pending_reinvestigations": [],
        "final_report": decision.final_report,
    }