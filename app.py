
from flask import Flask, request, jsonify,render_template
from flask_cors import CORS
from config import AppConfig
import uuid
from agents.orchestrator import get_orchestrator_agent
from agents.tool_specific_agents import get_tool_agent
from agents.models import OrchestratorFinalOutput

# ---- You will replace this with your actual Strands orchestrator call
def call_orchestrator(nl_prompt: str, target_tool: str, session_id: str = None):
    """
    This function should invoke your Strands Orchestrator agent.
    For now, it's a stub.
    """
    task = f"target_tool: {target_tool},nl_prompt: {nl_prompt}"
    orchestrator_agent = get_orchestrator_agent(session_id=session_id)
    res: OrchestratorFinalOutput = orchestrator_agent(task).structured_output
    return res
 
 
app = Flask(__name__)
CORS(app)
app.config.from_object(AppConfig)
 
 
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/session", methods=["POST"])
def create_session():
    session_id = str(uuid.uuid4())
    return jsonify({"session_id": session_id})


 
# ---------------------------------
# COMBINED (Optional One-Click)
# ---------------------------------
 
@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()

    nl_prompt = data.get("nl_prompt")
    target_tool = data.get("target_tool")
    session_id = data.get("session_id")

    if not nl_prompt or not target_tool:
        return jsonify({"error": "Missing nl_prompt or target_tool"}), 400

    orchestrator_output = call_orchestrator(nl_prompt, target_tool, session_id)
    print("################ ORCH OP")
    
    with open("debug_orchestrator_canonical_spec.txt", "w", encoding='utf-8') as f:
        f.write(str("canonical_spec: " + str(orchestrator_output.canonical_spec) + "\n\n"))

    with open("debug_orchestrator_tool_adaptation.txt", "w", encoding='utf-8') as f:
        f.write(str("tool_adaptation: " + str(orchestrator_output.tool_adaptation) + "\n\n"))

    print("Done upto here")

    try:
        ag = get_tool_agent(target_tool, session_id)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    # We also have a conscise description in orchestrator_output.generation_summary which can be used if needed.
    task = f"""
    canonical_spec: {orchestrator_output.canonical_spec}
    tool_adaptation: {orchestrator_output.tool_adaptation}
    target_tool: {target_tool}
    """
    
    response = ag(task)
    print("Agnet Response generated")

    # 🔹 Extract final assistant text correctly (based on your test2 output)
    try:
        script_text = response.message["content"][0]["text"]
    except Exception:
        # fallback safety
        script_text = str(response)

    script_text = script_text.strip()
    print("Extracted Script Text:")

    # 🔹 Safety: remove accidental markdown fences
    if script_text.startswith("```"):
        parts = script_text.split("```")
        if len(parts) >= 2:
            script_text = parts[1].strip()

    # 🔹 Return JSON instead of file download
    return jsonify({
        "script_code": script_text,
        "summary": orchestrator_output.generation_summary,
        "filename": f"{target_tool}_performance_test.txt"
    })
    
 
 
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False,host="0.0.0.0", port=5000)