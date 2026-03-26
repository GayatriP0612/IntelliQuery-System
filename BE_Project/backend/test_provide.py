import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.intent_agent.agent_orchestrator import IntentAgentOrchestrator
from dotenv import load_dotenv

load_dotenv()
orchestrator = IntentAgentOrchestrator()
# Set enable_llm_mapping to False to test rule-based logic first
orchestrator.enable_llm_mapping = True 

query = "show all the pending tickets"
result = orchestrator.run_intent_agent(query)
import json
with open('clean_output.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2)
