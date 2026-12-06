# from typing import List, Dict, Optional, Annotated, Any
# from typing_extensions import TypedDict
# from pydantic import BaseModel, Field
# import operator

# # --- Sub-structures for Detailed Findings ---

# class MitreMapping(BaseModel):
#     technique_id: str = Field(description="MITRE ATT&CK Technique ID, e.g., T1566")
#     technique_name: str = Field(description="Technique name, e.g., Phishing")

# class AgentFinding(BaseModel):
#     agent_name: str = Field(description="Name of the agent generating this finding")
#     detected: bool = Field(description="Whether a threat was identified")
#     attack_type: str = Field(description="Primary category: Phishing, Malware, Network, Exploitation, Credential, or None")
#     sub_type: str = Field(description="Specific sub-type (e.g., Spear Phishing, Ransomware, SQLi, Brute Force)")
#     confidence: float = Field(description="Confidence score from 0.0 to 1.0")
#     mitre_technique: Optional[MitreMapping] = None
#     evidence: List[str] = Field(default_factory=list, description="Extracted evidence artifacts")
#     reasoning: str = Field(description="Logic behind the agent's determination")

# class DebateTurn(BaseModel):
#     turn_number: int
#     agent_name: str
#     argument: str
#     agrees_with_consensus: bool
#     counter_evidence: List[str] = Field(default_factory=list)

# class FinalReport(BaseModel):
#     atk_type: str = Field(description="Final consensus attack type")
#     sub_type: str = Field(description="Final consensus sub type")
#     mitre_technique: str = Field(description="Mapped MITRE ATT&CK technique code/name")
#     evidence: List[str] = Field(description="Consolidated critical evidence")
#     reasoning: str = Field(description="Synthesized judge reasoning")
#     atk_chain: List[str] = Field(description="Chronological attack sequence steps")


# # --- Central State for LangGraph ---

# class AgentState(TypedDict):
#     """
#     Central shared state accessible by all agents in the graph.
#     """
#     raw_input: Dict[str, Any]
#     detection_findings: Annotated[Dict[str, AgentFinding], operator.ior]
#     consolidated_evidence: Annotated[List[str], operator.add]
#     moderator_summary: str
#     debate_history: Annotated[List[DebateTurn], operator.add]
#     debate_round: int
#     max_debate_rounds: int
#     final_report: Optional[FinalReport]


from typing import List, Dict, Optional, Annotated, Any
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
import operator


class MitreMapping(BaseModel):
    technique_id: str = Field(description="MITRE ATT&CK Technique ID, e.g., T1566")
    technique_name: str = Field(description="Technique name, e.g., Phishing")


class AgentFinding(BaseModel):
    agent_name: str = Field(description="Name of the agent generating this finding")
    detected: bool = Field(description="Explicit boolean verdict: True if threat detected, False otherwise")
    attack_type: str = Field(description="Primary category: Phishing, Malware, Network, Exploitation, Credential, or None")
    sub_type: str = Field(description="Specific sub-type (e.g., Spear Phishing, Trojans, SQLi, Cred Theft, or None)")
    confidence: float = Field(description="Confidence score from 0.0 to 1.0")
    mitre_technique: Optional[MitreMapping] = None
    evidence: List[str] = Field(default_factory=list, description="Extracted evidence artifacts")
    reasoning: str = Field(description="Logic behind the agent's determination")
    needs_clarification: bool = Field(default=False, description="Whether the agent flags ambiguity needing Judge review")
    ambiguity_notes: str = Field(default="", description="Specific ambiguous signals for Judge questioning")


class DebateTurn(BaseModel):
    turn_number: int
    agent_name: str
    argument: str
    agrees_with_consensus: bool
    counter_evidence: List[str] = Field(default_factory=list)


class JudgeQuestion(BaseModel):
    target_agent: str
    question: str
    round_number: int


class FinalReport(BaseModel):
    atk_type: str = Field(description="Final consensus attack type")
    sub_type: str = Field(description="Final consensus sub type")
    mitre_technique: str = Field(description="Mapped MITRE ATT&CK technique code/name")
    evidence: List[str] = Field(default_factory=list, description="Consolidated critical evidence")
    reasoning: str = Field(description="Synthesized judge reasoning and explanation")
    atk_chain: List[str] = Field(default_factory=list, description="Chronological attack sequence steps")


class AgentState(TypedDict):
    """Central shared LangGraph state for multi-agent threat triage, MAD, and Judge loop."""
    raw_input: Dict[str, Any]
    url_assets: Dict[str, Any]
    detection_findings: Annotated[Dict[str, AgentFinding], operator.ior]
    consolidated_evidence: Annotated[List[str], operator.add]
    moderator_summary: str
    debate_history: Annotated[List[DebateTurn], operator.add]
    judge_questions: Annotated[List[JudgeQuestion], operator.add]
    debate_round: int
    max_debate_rounds: int
    reinvestigation_count: int
    max_reinvestigations: int
    pending_reinvestigations: List[str]
    final_report: Optional[FinalReport]