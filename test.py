from strands import Agent
from strands.models import BedrockModel
from strands.session import FileSessionManager

# 1. Configure the model
bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    temperature=0.0,
    top_p=1.0,
    max_tokens=30000,
)

# 2. Initialize the Agent with a high max_tokens limit
# Setting max_tokens to 20,000+ ensures the long JMX XML isn't truncated.
ag = Agent(
    model=bedrock_model,
    system_prompt="""
        You are an Expert Performance Engineering Agent.
        TASK: Convert the 'canonical_spec' into a high-performance script for the TARGET_TOOL.

        STRICT OUTPUT RULES:
        1. Return ONLY the RAW source code. No markdown (```), no commentary.
        2. Start immediately with the correct file header for the TARGET_TOOL (e.g., '<?xml' for JMeter, 'import' for k6, '#include' for LoadRunner).

        CORE ENGINEERING REQUIREMENTS:
        - WORKLOAD: Strictly map ramp-up, steady-state, and ramp-down.
        - CORRELATION: You MUST extract dynamic values (like IDs) from responses and use them in subsequent requests.
        - AUTH: Implement a full OAuth2 Client Credentials flow. Cache the token for the duration of the thread/VU life to avoid auth-server hammering.
        - VALIDATION: Implement status code checks and SLA enforcement (p95 < 800ms) using TARGET_TOOL native features (e.g., k6 thresholds, JMeter assertions).
        - DATA: Use tool-specific parameterization (CSV/Data Files) for 'customerId'.
        - THINK TIME: Implement a non-blocking 2s think time between requests.
        """,
    session_manager=FileSessionManager(session_id = "test")
)

# --- Data Inputs ---
canonical_spec = """metadata={'target_tool': 'jmeter', 'test_name': 'Load Test - Create Order and Get Order', 'version': '1.0', 'created_date': '2024-01-01'} test_strategy={'type': 'load', 'description': 'Standard load test with ramp-up, steady state, and ramp-down phases', 'duration_total': '1080s', 'pattern': 'gradual_increase_sustain_decrease'} environment={'base_url': '[https://api.example.com](https://api.example.com)', 'timeout': '30s', 'connection_pool': {'max_connections': 100, 'keep_alive': True}, 'protocol': 'https', 'port': 443} authentication={'required': True, 'type': 'OAuth2', 'flow': 'client_credentials', 'token_endpoint': '[https://auth.example.com/oauth/token](https://auth.example.com/oauth/token)', 'scope': 'orders.read orders.write', 'token_sharing': 'per_thread', 'credentials': {'client_id': '${CLIENT_ID}', 'client_secret': '${CLIENT_SECRET}'}, 'token_refresh_threshold': '300s'} workload_model={'virtual_users': 50, 'stages': [{'stage': 'ramp_up', 'duration': '120s', 'target_users': 50, 'pattern': 'linear_increase', 'start_users': 0}, {'stage': 'steady_state', 'duration': '900s', 'target_users': 50, 'pattern': 'constant', 'start_users': 50}, {'stage': 'ramp_down', 'duration': '60s', 'target_users': 0, 'pattern': 'linear_decrease', 'start_users': 50}], 'think_time': {'value': '2s', 'type': 'fixed', 'distribution': 'constant'}, 'data_sources': [{'name': 'customer_data', 'type': 'csv', 'file_path': 'customer_data.csv', 'fields': ['customerId'], 'usage_pattern': 'sequential', 'sharing_mode': 'all_threads', 'recycle_on_eof': True, 'stop_thread_on_eof': False}], 'parameterization': [{'parameter': 'customerId', 'source': 'csv', 'source_name': 'customer_data', 'field_name': 'customerId'}, {'parameter': 'amount', 'source': 'function', 'generator': 'random_decimal', 'min': 10.0, 'max': 1000.0, 'decimal_places': 2}], 'dynamic_data': [{'parameter': 'order_id', 'extraction_from': 'POST /orders response', 'extraction_path': '$.id', 'extraction_method': 'json_path', 'used_in': 'GET /orders/{id}', 'scope': 'thread_local'}]} scenarios=[{'name': 'Create Order and Get Order', 'type': 'workflow', 'weight': 70, 'enabled': True, 'steps': [{'step_id': 1, 'name': 'Create Order', 'method': 'POST', 'endpoint': '/orders', 'headers': {'Content-Type': 'application/json', 'Authorization': 'Bearer ${oauth_token}'}, 'body': {'customerId': '${customerId}', 'amount': '${amount}'}, 'body_type': 'json', 'response_extraction': [{'parameter': 'order_id', 'path': '$.id', 'scope': 'workflow', 'extractor_type': 'json_path', 'match_number': 1}], 'assertions': [{'type': 'status_code', 'expected': 201, 'name': 'Status Code Assertion'}, {'type': 'response_time', 'threshold': '2000ms', 'name': 'Response Time Assertion'}]}, {'step_id': 2, 'name': 'Get Order Details', 'method': 'GET', 'endpoint': '/orders/${order_id}', 'headers': {'Authorization': 'Bearer ${oauth_token}'}, 'assertions': [{'type': 'status_code', 'expected': 200, 'name': 'Status Code Assertion'}, {'type': 'response_body', 'contains': '${order_id}', 'name': 'Response Contains Order ID'}]}]}, {'name': 'Get Orders with Limit', 'type': 'single_request', 'weight': 30, 'enabled': True, 'method': 'GET', 'endpoint': '/orders', 'headers': {'Authorization': 'Bearer ${oauth_token}'}, 'query_parameters': {'limit': 10}, 'assertions': [{'type': 'status_code', 'expected': 200, 'name': 'Status Code Assertion'}, {'type': 'response_time', 'threshold': '1000ms', 'name': 'Response Time Assertion'}]}] sla={'performance_criteria': [{'metric': 'response_time', 'percentile': '95th', 'threshold': '800ms', 'applies_to': 'all_requests'}, {'metric': 'error_rate', 'threshold': '1%', 'applies_to': 'all_requests'}, {'metric': 'throughput', 'threshold': '50 requests/second', 'applies_to': 'all_requests'}], 'availability': {'uptime': '99.9%', 'max_consecutive_failures': 5}}"""
tool_adaptation = """execution_model='thread_group_based' scheduling_strategy='ultimate_thread_group_with_phases' correlation_strategy='jsr223_postprocessor_with_json_extractor' data_parameterization_strategy='csv_data_set_config_with_random_functions'"""

task = f"canonical_spec: {canonical_spec}\ntool_adaptation: {tool_adaptation}\ntarget_tool: 'jmeter'"

# 3. Execute
try:
    response = ag(task)
    print(response)
except Exception as e:
    print(f"Error: {e}")