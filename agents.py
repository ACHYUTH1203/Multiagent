import json
from typing import Dict, Any
from state import AgentState, AgentFinding, DebateTurn, FinalReport
from llm import llm, get_agent_prompt
from langchain_core.messages import SystemMessage, HumanMessage

def run_detection_agent(agent_key: str, raw_input: Dict[str, Any], extra_instruction: str = None) -> AgentFinding:
    """Executes structured analysis for any detection agent."""
    system_instruction = get_agent_prompt(
        agent_type=agent_key, 
        custom_instruction=extra_instruction
    )
    
    structured_llm = llm.with_structured_output(AgentFinding)
    
    messages = [
        SystemMessage(content=system_instruction),
        HumanMessage(content=f"Analyze the following security event payload:\n{json.dumps(raw_input, indent=2)}")
    ]
    
    try:
        finding: AgentFinding = structured_llm.invoke(messages)
        return finding
    except Exception as e:
        return AgentFinding(
            agent_name=f"{agent_key.capitalize()} Agent",
            detected=False,
            attack_type="None",
            sub_type="None",
            confidence=0.0,
            evidence=[],
            reasoning=f"Agent execution fallback: {str(e)}"
        )

# --- LangGraph Node Functions ---

def detection_node(agent_key: str):
    def node(state: AgentState) -> Dict:
        extra_rule = "Be strict on suspicious indicators. Map detected activity to MITRE ATT&CK if found."
        finding = run_detection_agent(agent_key, state["raw_input"], extra_instruction=extra_rule)
        evidence = finding.evidence if finding.detected else []
        return {
            "detection_findings": {agent_key: finding},
            "consolidated_evidence": evidence
        }
    return node

def moderator_node(state: AgentState) -> Dict:
    findings = state["detection_findings"]
    active_threats = [f for f in findings.values() if f.detected]
    
    summary = f"Moderator evaluated {len(findings)} agent reports. "
    summary += f"Found {len(active_threats)} active threat detection(s): "
    summary += ", ".join([f"{f.agent_name} ({f.attack_type}/{f.sub_type})" for f in active_threats])
    
    return {"moderator_summary": summary}

def debate_node(state: AgentState) -> Dict:
    current_round = state.get("debate_round", 1)
    findings = state["detection_findings"]
    
    turns = []
    for key, finding in findings.items():
        if finding.detected:
            turns.append(DebateTurn(
                turn_number=current_round,
                agent_name=finding.agent_name,
                argument=f"Round {current_round}: Confirming detection of {finding.sub_type} based on evidence: {', '.join(finding.evidence)}",
                agrees_with_consensus=True,
                counter_evidence=[]
            ))
            
    return {
        "debate_history": turns,
        "debate_round": current_round + 1
    }

def judge_node(state: AgentState) -> Dict:
    system_instruction = get_agent_prompt(
        agent_type="judge",
        custom_instruction="Prioritize high-confidence threats. Construct a chronological attack sequence."
    )
    
    structured_llm = llm.with_structured_output(FinalReport)
    
    payload_summary = {
        "moderator_summary": state.get("moderator_summary"),
        "findings": {k: v.model_dump() for k, v in state["detection_findings"].items()},
        "debate_history": [d.model_dump() for d in state.get("debate_history", [])]
    }
    
    messages = [
        SystemMessage(content=system_instruction),
        HumanMessage(content=f"Synthesize this evaluation data into a Final Incident Report:\n{json.dumps(payload_summary, indent=2)}")
    ]
    
    try:
        report: FinalReport = structured_llm.invoke(messages)
    except Exception:
        active = [f for f in state["detection_findings"].values() if f.detected]
        primary = max(active, key=lambda x: x.confidence) if active else None
        
        report = FinalReport(
            atk_type=primary.attack_type if primary else "None",
            sub_type=primary.sub_type if primary else "None",
            mitre_technique=primary.mitre_technique.technique_id if primary and primary.mitre_technique else "N/A",
            evidence=state.get("consolidated_evidence", []),
            reasoning=primary.reasoning if primary else "No threats detected.",
            atk_chain=[f"{f.agent_name}: {f.sub_type}" for f in active] if active else ["Normal Operation"]
        )
        
    return {"final_report": report}