# from langgraph.graph import StateGraph, START, END
# from state import AgentState
# from agents import (
#     detection_node,
#     moderator_node,
#     debate_node,
#     judge_node
# )

# def build_security_graph():
#     builder = StateGraph(AgentState)
    
#     # 1. Specialized Detection Nodes
#     builder.add_node("phishing_agent", detection_node("phishing"))
#     builder.add_node("malware_agent", detection_node("malware"))
#     builder.add_node("network_agent", detection_node("network"))
#     builder.add_node("exploitation_agent", detection_node("exploitation"))
#     builder.add_node("credential_agent", detection_node("credential"))
    
#     # 2. Orchestration Nodes
#     builder.add_node("evidence_debate", debate_node)
#     builder.add_node("moderator", moderator_node)
#     builder.add_node("judge", judge_node)
    
#     # 3. Parallel Fan-out Execution
#     builder.add_edge(START, "phishing_agent")
#     builder.add_edge(START, "malware_agent")
#     builder.add_edge(START, "network_agent")
#     builder.add_edge(START, "exploitation_agent")
#     builder.add_edge(START, "credential_agent")
    
#     # 4. Fan-in into Debate Layer
#     builder.add_edge("phishing_agent", "evidence_debate")
#     builder.add_edge("malware_agent", "evidence_debate")
#     builder.add_edge("network_agent", "evidence_debate")
#     builder.add_edge("exploitation_agent", "evidence_debate")
#     builder.add_edge("credential_agent", "evidence_debate")
    
#     # 5. Pipeline: Debate -> Moderator -> Judge -> END
#     builder.add_edge("evidence_debate", "moderator")
#     builder.add_edge("moderator", "judge")
#     builder.add_edge("judge", END)
    
#     return builder.compile()

# app_graph = build_security_graph()

from langgraph.graph import StateGraph, START, END
from state import AgentState
from agents import (
    url_ingestion_node,
    detection_node,
    debate_node,
    moderator_node,
    judge_node,
)


def route_after_judge(state: AgentState):
    """
    Allows Judge to send targeted questions back to specific agents on the same input
    for at most 2 reinvestigation iterations before finalizing the report.
    """
    pending = state.get("pending_reinvestigations", [])
    reinvest_count = state.get("reinvestigation_count", 0)
    max_reinvest = state.get("max_reinvestigations", 2)

    if pending and reinvest_count <= max_reinvest:
        return [f"{key}_agent" for key in pending]
    return END


def build_security_graph():
    builder = StateGraph(AgentState)

    builder.add_node("url_ingestion", url_ingestion_node)
    builder.add_node("phishing_agent", detection_node("phishing"))
    builder.add_node("malware_agent", detection_node("malware"))
    builder.add_node("network_agent", detection_node("network"))
    builder.add_node("exploitation_agent", detection_node("exploitation"))
    builder.add_node("credential_agent", detection_node("credential"))
    builder.add_node("evidence_debate", debate_node)
    builder.add_node("moderator", moderator_node)
    builder.add_node("judge", judge_node)

    builder.add_edge(START, "url_ingestion")

    for agent_node in [
        "phishing_agent",
        "malware_agent",
        "network_agent",
        "exploitation_agent",
        "credential_agent",
    ]:
        builder.add_edge("url_ingestion", agent_node)
        builder.add_edge(agent_node, "evidence_debate")

    builder.add_edge("evidence_debate", "moderator")
    builder.add_edge("moderator", "judge")

    builder.add_conditional_edges(
        "judge",
        route_after_judge,
        {
            "phishing_agent": "phishing_agent",
            "malware_agent": "malware_agent",
            "network_agent": "network_agent",
            "exploitation_agent": "exploitation_agent",
            "credential_agent": "credential_agent",
            END: END,
        },
    )

    return builder.compile()


app_graph = build_security_graph()