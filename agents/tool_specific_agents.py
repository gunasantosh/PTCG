from strands import Agent
from strands.models import BedrockModel
from strands.session import FileSessionManager
from .prompts import jmeter_prompt, k6_prompt, loadrunner_prompt

bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    temperature=0.0,
    top_p=1.0,
    max_tokens=30000,
)

def get_tool_agent(tool_name: str, session_id: str = None):
    session_manager = FileSessionManager(session_id=session_id) if session_id else None
    
    if tool_name.lower() == "jmeter":
        return Agent(
            model=bedrock_model,
            system_prompt=jmeter_prompt,
            session_manager=session_manager
        )
    
    elif tool_name.lower() == "k6":
        return Agent(
            model=bedrock_model,
            system_prompt=k6_prompt,
            session_manager=session_manager
        )

    elif tool_name.lower() == "loadrunner":
        return Agent(
            model=bedrock_model,
            system_prompt=loadrunner_prompt,
            session_manager=session_manager
        )
    else:
        raise ValueError(f"Unknown tool: {tool_name}")