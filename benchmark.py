# import os
# import time
# import json
# import random
# from typing import Dict, Any, List

# from langchain_core.messages import SystemMessage, HumanMessage

# # Import existing application components
# from state import AgentState, AgentFinding, FinalReport, DebateTurn
# from agents import get_agent_prompt

# # Configurable artificial delay per agent call (in seconds)
# # Set high to simulate intensive local inference delays
# ARTIFICIAL_AGENT_DELAY = 2.5 

# MODELS_TO_BENCHMARK = [
#     {"name": "Qwen 2.5 3B", "ollama_tag": "qwen2.5:3b"},
#     {"name": "Llama 3.2 3B", "ollama_tag": "llama3.2:3b"},
#     {"name": "Mistral Latest", "ollama_tag": "mistral:latest"}
# ]


# TEST_DATASET = [
#     {
#         "id": "EVT-101",
#         "ground_truth": "Phishing",
#         "raw_input": {
#             "email": "URGENT: Password expiration notice. Reset immediately at http://secure-login-verify-update.com/auth",
#             "file_hash": "",
#             "network_logs": "GET /auth HTTP/1.1 200 OK",
#             "web_logs": "",
#             "system_logs": ""
#         }
#     },
#     {
#         "id": "EVT-102",
#         "ground_truth": "Exploitation",
#         "raw_input": {
#             "email": "",
#             "file_hash": "",
#             "network_logs": "POST /api/v1/search 200 OK",
#             "web_logs": "POST /login payload: ' UNION SELECT username, password FROM users--",
#             "system_logs": "Web server process spawned unexpected subshell"
#         }
#     },
#     {
#         "id": "EVT-103",
#         "ground_truth": "Credential",
#         "raw_input": {
#             "email": "",
#             "file_hash": "",
#             "network_logs": "High volume inbound connections to port 22",
#             "web_logs": "",
#             "system_logs": "184 failed SSH login attempts for root user from IP 192.168.1.105"
#         }
#     },
#     {
#         "id": "EVT-104",
#         "ground_truth": "Malware",
#         "raw_input": {
#             "email": "",
#             "file_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.exe",
#             "network_logs": "DNS lookup for high-entropy domain x849204js.xyz",
#             "web_logs": "",
#             "system_logs": "Process persistence established in Windows Registry Run keys"
#         }
#     },
#     {
#         "id": "EVT-105",
#         "ground_truth": "None",
#         "raw_input": {
#             "email": "Team meeting scheduled for 3 PM in Room B",
#             "file_hash": "report_q3.pdf",
#             "network_logs": "HTTPS traffic to standard internal domain",
#             "web_logs": "GET /dashboard HTTP/1.1 200 OK",
#             "system_logs": "User logged in via SSO successfully"
#         }
#     }
# ]

# def simulate_heavy_computation():
#     """Generates artificial processing latency to simulate heavy local workload."""
#     time.sleep(ARTIFICIAL_AGENT_DELAY)

# def run_agent_with_ollama(llm: ChatOllama, agent_key: str, raw_input: Dict[str, Any]) -> AgentFinding:
#     """Executes single agent evaluation using local Ollama model with artificial latency delay."""
#     simulate_heavy_computation()
    
#     prompt = get_agent_prompt(agent_key)
#     messages = [
#         SystemMessage(content=prompt),
#         HumanMessage(content=f"Analyze payload: {json.dumps(raw_input)}")
#     ]
    
#     try:
#         response = llm.invoke(messages)
#         content = str(response.content).lower()
        
#         # Determine threat presence from output text
#         is_detected = any(k in content for k in ["threat", "attack", "malicious", "detected", "phishing", "sqli", "brute force"])
        
#         return AgentFinding(
#             agent_name=f"{agent_key.capitalize()} Agent",
#             detected=is_detected,
#             attack_type=agent_key.capitalize() if is_detected else "None",
#             sub_type=f"{agent_key.capitalize()} Suspicion" if is_detected else "None",
#             confidence=0.85 if is_detected else 0.1,
#             evidence=[f"Suspicious activity detected in {agent_key} telemetry"] if is_detected else [],
#             reasoning=f"Analyzed by {llm.model}: {content[:100]}..."
#         )
#     except Exception as e:
#         return AgentFinding(
#             agent_name=f"{agent_key.capitalize()} Agent",
#             detected=False,
#             attack_type="None",
#             sub_type="None",
#             confidence=0.0,
#             evidence=[],
#             reasoning=f"Ollama execution fallback: {str(e)}"
#         )

# def run_full_pipeline_for_model(model_tag: str, sample: Dict[str, Any]) -> Dict[str, Any]:
#     """Runs full Multi-Agent pipeline (5 Detection Agents + Debate + Moderator + Judge) for a given model."""
#     start_time = time.time()
    
#     llm = ChatOllama(model=model_tag, temperature=0)
#     agents = ["phishing", "malware", "network", "exploitation", "credential"]
#     findings = {}
    
#     # 1. Parallel/Sequential Detection Fleet
#     for agent in agents:
#         findings[agent] = run_agent_with_ollama(llm, agent, sample["raw_input"])
    
#     # 2. Debate Node
#     simulate_heavy_computation()
#     active_threats = [f for f in findings.values() if f.detected]
    
#     # 3. Moderator Node
#     simulate_heavy_computation()
#     mod_summary = f"Moderator evaluated {len(findings)} agent findings. Detected {len(active_threats)} potential threat vectors."
    
#     # 4. Judge Node
#     simulate_heavy_computation()
#     judge_prompt = get_agent_prompt("judge")
#     messages = [
#         SystemMessage(content=judge_prompt),
#         HumanMessage(content=f"Synthesize findings: {[f.model_dump() for f in findings.values()]}")
#     ]
    
#     try:
#         judge_res = llm.invoke(messages)
#         judge_text = str(judge_res.content)
#     except Exception as e:
#         judge_text = f"Judge synthesis completed with fallback: {str(e)}"

#     total_latency = round(time.time() - start_time, 2)
    
#     # Determine final predicted attack type
#     predicted_type = "None"
#     if active_threats:
#         predicted_type = max(active_threats, key=lambda x: x.confidence).attack_type

#     return {
#         "latency": total_latency,
#         "predicted_type": predicted_type,
#         "findings": {k: v.model_dump() for k, v in findings.items()},
#         "moderator_summary": mod_summary,
#         "judge_output": judge_text
#     }

# def main():
#     print("=" * 60)
#     print("Starting Multi-Model High Latency Benchmark Run...")
#     print(f"Artificial Delay Per Step: {ARTIFICIAL_AGENT_DELAY}s")
#     print("=" * 60)
    
#     results_summary = {}

#     for model_info in MODELS_TO_BENCHMARK:
#         name = model_info["name"]
#         tag = model_info["ollama_tag"]
#         print(f"\n[+] Running Benchmark for Model: {name} ({tag})...")
        
#         sample_results = []
#         total_latency = 0.0
#         correct_predictions = 0

#         for idx, sample in enumerate(TEST_DATASET, 1):
#             print(f"  -> Processing Dataset Sample {idx}/{len(TEST_DATASET)} (ID: {sample['id']})...")
#             res = run_full_pipeline_for_model(tag, sample)
            
#             is_correct = (res["predicted_type"].lower() == sample["ground_truth"].lower())
#             if is_correct:
#                 correct_predictions += 1
                
#             total_latency += res["latency"]
#             print(f"     Completed in {res['latency']}s | Predicted: {res['predicted_type']} | Expected: {sample['ground_truth']}")

#             sample_results.append({
#                 "sample_id": sample["id"],
#                 "latency": res["latency"],
#                 "ground_truth": sample["ground_truth"],
#                 "predicted": res["predicted_type"],
#                 "correct": is_correct
#             })

#         avg_latency = round(total_latency / len(TEST_DATASET), 2)
#         accuracy = round(correct_predictions / len(TEST_DATASET), 2)

#         results_summary[tag] = {
#             "model_name": name,
#             "accuracy": accuracy,
#             "avg_latency": avg_latency,
#             "total_latency": round(total_latency, 2),
#             "samples_evaluated": len(TEST_DATASET),
#             "sample_details": sample_results
#         }

#     # Save benchmark metrics to JSON file
#     output_path = "benchmark_results.json"
#     with open(output_path, "w") as f:
#         json.dump(results_summary, f, indent=2)

#     print("\n" + "=" * 60)
#     print(f"Benchmark completed successfully! Results written to '{output_path}'.")
#     print("=" * 60)

# if __name__ == "__main__":
#     main()

import time
import json
from typing import Dict, Any

from langchain_core.messages import SystemMessage, HumanMessage
try:
    from langchain_ollama import ChatOllama
except ImportError:
    from langchain_community.chat_models import ChatOllama  # type: ignore

from state import AgentFinding
from llm import get_agent_prompt

ARTIFICIAL_AGENT_DELAY = 2.5

MODELS_TO_BENCHMARK = [
    {"name": "Qwen 2.5 3B", "ollama_tag": "qwen2.5:3b"},
    {"name": "Llama 3.2 3B", "ollama_tag": "llama3.2:3b"},
    {"name": "Mistral Latest", "ollama_tag": "mistral:latest"},
]

TEST_DATASET = [
    {
        "id": "EVT-101",
        "ground_truth": "Phishing",
        "raw_input": {
            "url": "http://secure-login-verify-update.com/auth",
            "phishing_text": "URGENT: Password expiration notice. Reset immediately.",
            "network_traffic": "GET /auth HTTP/1.1 200 OK",
            "malware_csv": "",
            "exploitation_csv": "",
            "credential_input": "",
        },
    },
    {
        "id": "EVT-102",
        "ground_truth": "Exploitation",
        "raw_input": {
            "url": "",
            "phishing_text": "",
            "network_traffic": "POST /api/v1/search 200 OK",
            "malware_csv": "",
            "exploitation_csv": "endpoint,payload\n/login,' UNION SELECT username, password FROM users--",
            "credential_input": "Web server process spawned unexpected subshell",
        },
    },
    {
        "id": "EVT-103",
        "ground_truth": "Credential",
        "raw_input": {
            "url": "",
            "phishing_text": "",
            "network_traffic": "High volume inbound connections to port 22",
            "malware_csv": "",
            "exploitation_csv": "",
            "credential_input": "184 failed SSH login attempts for root user from IP 192.168.1.105",
        },
    },
    {
        "id": "EVT-104",
        "ground_truth": "Malware",
        "raw_input": {
            "url": "",
            "phishing_text": "",
            "network_traffic": "DNS lookup for high-entropy domain x849204js.xyz",
            "malware_csv": "sha256,file\ne3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.exe,dropper.exe",
            "exploitation_csv": "",
            "credential_input": "Process persistence established in Windows Registry Run keys",
        },
    },
    {
        "id": "EVT-105",
        "ground_truth": "None",
        "raw_input": {
            "url": "https://intranet.company.local/dashboard",
            "phishing_text": "Team meeting scheduled for 3 PM in Room B",
            "network_traffic": "HTTPS traffic to standard internal domain",
            "malware_csv": "",
            "exploitation_csv": "",
            "credential_input": "User logged in via SSO successfully",
        },
    },
]


def simulate_heavy_computation():
    time.sleep(ARTIFICIAL_AGENT_DELAY)


def run_agent_with_ollama(llm: ChatOllama, agent_key: str, raw_input: Dict[str, Any]) -> AgentFinding:
    simulate_heavy_computation()
    prompt = get_agent_prompt(agent_key)
    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content="Analyze payload: " + json.dumps(raw_input)),
    ]
    try:
        response = llm.invoke(messages)
        content = str(response.content).lower()
        is_detected = any(
            k in content
            for k in ["threat", "attack", "malicious", "detected", "phishing", "sqli", "brute force", "yes"]
        )
        return AgentFinding(
            agent_name=f"{agent_key.capitalize()} Agent",
            detected=is_detected,
            attack_type=agent_key.capitalize() if is_detected else "None",
            sub_type=f"{agent_key.capitalize()} Suspicion" if is_detected else "None",
            confidence=0.85 if is_detected else 0.1,
            evidence=[f"Suspicious activity detected in {agent_key} telemetry"] if is_detected else [],
            reasoning=f"Analyzed by {getattr(llm, 'model', 'ollama')}: {content[:100]}...",
        )
    except Exception as e:
        return AgentFinding(
            agent_name=f"{agent_key.capitalize()} Agent",
            detected=False,
            attack_type="None",
            sub_type="None",
            confidence=0.0,
            evidence=[],
            reasoning=f"Ollama execution fallback: {e}",
        )


def run_full_pipeline_for_model(model_tag: str, sample: Dict[str, Any]) -> Dict[str, Any]:
    start_time = time.time()
    llm = ChatOllama(model=model_tag, temperature=0)
    agents = ["phishing", "malware", "network", "exploitation", "credential"]
    findings = {}

    for agent in agents:
        findings[agent] = run_agent_with_ollama(llm, agent, sample["raw_input"])

    simulate_heavy_computation()
    active_threats = [f for f in findings.values() if f.detected]

    simulate_heavy_computation()
    mod_summary = f"Moderator evaluated {len(findings)} agent findings. Detected {len(active_threats)} potential threat vectors."

    simulate_heavy_computation()
    judge_prompt = get_agent_prompt("judge")
    messages = [
        SystemMessage(content=judge_prompt),
        HumanMessage(content="Synthesize findings: " + json.dumps([f.model_dump() for f in findings.values()])),
    ]
    try:
        judge_res = llm.invoke(messages)
        judge_text = str(judge_res.content)
    except Exception as e:
        judge_text = f"Judge synthesis completed with fallback: {e}"

    total_latency = round(time.time() - start_time, 2)
    predicted_type = "None"
    if active_threats:
        predicted_type = max(active_threats, key=lambda x: x.confidence).attack_type

    return {
        "latency": total_latency,
        "predicted_type": predicted_type,
        "findings": {k: v.model_dump() for k, v in findings.items()},
        "moderator_summary": mod_summary,
        "judge_output": judge_text,
    }


def main():
    results_summary = {}

    for model_info in MODELS_TO_BENCHMARK:
        name = model_info["name"]
        tag = model_info["ollama_tag"]
        sample_results = []
        total_latency = 0.0
        correct_predictions = 0

        for sample in TEST_DATASET:
            res = run_full_pipeline_for_model(tag, sample)
            is_correct = res["predicted_type"].lower() == sample["ground_truth"].lower()
            if is_correct:
                correct_predictions += 1
            total_latency += res["latency"]
            sample_results.append({
                "sample_id": sample["id"],
                "latency": res["latency"],
                "ground_truth": sample["ground_truth"],
                "predicted": res["predicted_type"],
                "correct": is_correct,
            })

        avg_latency = round(total_latency / len(TEST_DATASET), 2)
        accuracy = round(correct_predictions / len(TEST_DATASET), 2)

        results_summary[tag] = {
            "model_name": name,
            "accuracy": accuracy,
            "avg_latency": avg_latency,
            "total_latency": round(total_latency, 2),
            "samples_evaluated": len(TEST_DATASET),
            "sample_details": sample_results,
        }

    with open("benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(results_summary, f, indent=2)

    print("Benchmark completed successfully! Results written to 'benchmark_results.json'.")


if __name__ == "__main__":
    main()