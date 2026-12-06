# import os
# from typing import Dict, Any, Optional
# from langchain_google_genai import ChatGoogleGenerativeAI
# from dotenv import load_dotenv
# # Retrieve key from either GEMINI_API_KEY or GOOGLE_API_KEY
# load_dotenv()
# api_key = os.getenv("GEMINI_API_KEY") 

# if not api_key:
#     raise ValueError(
#         "API Key missing! Please set GEMINI_API_KEY environment variable or "
#         "pass api_key directly to ChatGoogleGenerativeAI."
#     )

# # Initialize Gemini LLM
# llm = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash",
#     temperature=0,
#     google_api_key=api_key
# )

# # --- System Instructions Registry ---

# SYSTEM_INSTRUCTIONS: Dict[str, str] = {
#     "phishing": (
#         "You are an expert Cyber Security Phishing Analysis Agent. "
#         "Analyze email contents, SMS messages, and URLs for phishing threats such as "
#         "Email Phishing, Vishing, Spear Phishing, Quishing, or Malicious Links. "
#         "Focus on headers, domain spoofing, urgency cues, and suspicious parameters."
#     ),
#     "malware": (
#         "You are an expert Malware Forensics Agent. "
#         "Inspect file metadata, code execution traces, hashes, and dropped binaries. "
#         "Identify threats like Trojans, Ransomware, Worms, Malicious Scripts, or Suspicious Executables."
#     ),
#     "network": (
#         "You are an expert Network Traffic Analysis Agent. "
#         "Examine network connection logs, PCAP summaries, and packet counts. "
#         "Identify threats such as DDoS, DoS, C2 communication, Port Scanning, or Suspicious Traffic."
#     ),
#     "exploitation": (
#         "You are an expert Web Application Exploitation Agent. "
#         "Analyze HTTP requests, payload strings, and app logs. "
#         "Detect exploits like SQL Injection, XSS, Remote Code Execution (RCE), Command Injection, or Buffer Overflow."
#     ),
#     "credential": (
#         "You are an expert Endpoint & Identity Threat Agent. "
#         "Analyze system authentication logs and user behavior records. "
#         "Detect credential threats such as Brute Force, Keylogging, Session Hijacking, Password Spraying, or Credential Theft."
#     ),
#     "debate": (
#         "You are a Multi-Agent Debate participant. "
#         "Critically evaluate findings from other agents, verify evidence consistency, "
#         "and point out discrepancies or corroborations."
#     ),
#     "moderator": (
#         "You are the Security Operations Moderator. "
#         "Summarize active threat findings across all agents and organize evidence to facilitate clean consensus."
#     ),
#     "judge": (
#         "You are the Final Security Incident Judge. "
#         "Review all agent findings, moderator summaries, and debate arguments. "
#         "Determine the final threat classification, map to MITRE ATT&CK, and generate the ultimate incident report."
#     )
# }


# def get_agent_prompt(
#     agent_type: str, 
#     custom_instruction: Optional[str] = None, 
#     context_override: Optional[str] = None
# ) -> str:
#     """
#     Callable function to fetch and dynamically update or augment system instructions.
#     """
#     if context_override:
#         base_prompt = context_override
#     else:
#         base_prompt = SYSTEM_INSTRUCTIONS.get(agent_type.lower(), "You are a Cyber Security Assistant.")
    
#     if custom_instruction:
#         base_prompt += f"\n\n[ADDITIONAL CONTEXT & DIRECTIVES]:\n{custom_instruction}"
        
#     return base_prompt

import os
from typing import Dict, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError(
        "API Key missing! Please set GEMINI_API_KEY (or GOOGLE_API_KEY) environment variable."
    )

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    google_api_key=api_key,
)

SYSTEM_INSTRUCTIONS: Dict[str, str] = {
    "phishing": (
        "You are an expert Phishing Detection Agent. "
        "Read the email, message, website text, or fetched page content and decide clearly "
        "(detected: true/false) whether it is a phishing attempt. "
        "Classify sub_type among: Email Phishing, Vishing, Spear Phishing, Quishing, Malicious Links, or None."
    ),
    "malware": (
        "You are an expert Malware Analysis Agent. "
        "Inspect the fetched HTML, CSS, JavaScript code, file artifacts, and MALWARE CSV input. "
        "Decide clearly (detected: true/false) whether malware or malicious script/payload behavior is present, "
        "and categorize sub_type among: Trojans, Ransomware, Worms, Malicious Scripts, Docs/Exes, or None."
    ),
    "network": (
        "You are an expert Network Traffic Agent. "
        "Examine the network traffic input (including CSV/CICFlowMeter records, connection logs, or PCAP summaries). "
        "Identify threats such as DDoS, DoS, C2, N/w Scanning, Suspicious N/w Activity, or None."
    ),
    "exploitation": (
        "You are an expert Web Exploitation Agent. "
        "Focus on whether exploitation is occurring across the fetched HTML, CSS, JavaScript, web payloads, "
        "and EXPLOITATION CSV input. "
        "Identify sub_type among: SQL Injection, XSS, RCE, Cmd Injection, Buffer Overflow, CS Exploitation, or None."
    ),
    "credential": (
        "You are an expert Credential Theft Agent. "
        "Inspect the fetched HTML, CSS, JavaScript (login harvesting forms, keylogger hooks, token exfiltration, "
        "fake login pages) and endpoint/auth logs to determine if credential theft is occurring (detected: true/false). "
        "Identify sub_type among: Brute Force, Key Logging, Session Hijacking, Password Spraying, Cred Theft, or None."
    ),
    "debate": (
        "You are a Multi-Agent Debate (MAD) participant. "
        "Critically evaluate agent findings against evidence, check consistency across inputs, "
        "and flag ambiguous signals."
    ),
    "moderator": (
        "You are the Security Operations Moderator. "
        "Share findings across agents, highlight corroborations or ambiguities, and prepare a briefing for the Judge."
    ),
    "judge": (
        "You are the Final Security Incident Judge. "
        "Review all agent findings, debate turns, and moderator summaries. "
        "If anything is ambiguous or conflicting and reinvestigation rounds remain (max 2), ask targeted questions "
        "to the relevant agents to re-examine the exact same input. Once resolved or at max iterations, "
        "produce a thorough FinalReport with atk_type, sub_type, mitre_technique, evidence, reasoning, and atk_chain."
    ),
}


def get_agent_prompt(
    agent_type: str,
    custom_instruction: Optional[str] = None,
    context_override: Optional[str] = None,
) -> str:
    if context_override:
        base_prompt = context_override
    else:
        base_prompt = SYSTEM_INSTRUCTIONS.get(
            agent_type.lower(), "You are a Cyber Security Assistant."
        )
    if custom_instruction:
        base_prompt += f"\n\n[ADDITIONAL CONTEXT & DIRECTIVES]:\n{custom_instruction}"
    return base_prompt