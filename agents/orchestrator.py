from strands import Agent
from strands.models import BedrockModel
from strands.session import FileSessionManager
from .models import OrchestratorFinalOutput
from .prompts import orchestrator_prompt

orchestrator_model = BedrockModel(
    model_id="us.anthropic.claude-3-5-haiku-20241022-v1:0",
    temperature=0.27,
    top_p=1.0,
    max_tokens=8000,
)

def get_orchestrator_agent(session_id: str = None):
    session_manager = FileSessionManager(session_id=session_id) if session_id else None
    return Agent(
        model=orchestrator_model,
        system_prompt=orchestrator_prompt, 
        structured_output_model=OrchestratorFinalOutput,
        session_manager=session_manager
    )
