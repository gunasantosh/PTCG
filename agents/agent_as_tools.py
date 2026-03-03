# tools.py
from strands import Agent, tool
from .prompts import (
    intent_classifier_prompt,
    requirement_structurer_prompt,
    canonical_spec_builder_prompt,
    tool_adaptation_prompt,
    spec_validator_prompt,
    performance_test_documentation_prompt
)


@tool
def intent_normalizer_agent(user_prompt, tool_target):
    """
    Extracts structured performance test requirements from natural language input.
    Produces tool‑agnostic normalized requirement JSON.
    """
    agent = Agent(system_prompt=intent_classifier_prompt)
    return agent(f"user promt: {user_prompt}, tool target: {tool_target}")


@tool
def requirement_structurer_agent(extracted_requirements, tool_target):
    """
    Converts extracted requirements into a higher‑level behavioral model.
    Produces tool‑agnostic workload, scenario, data, and SLA structures.
    """
    agent = Agent(system_prompt=requirement_structurer_prompt)
    return agent(f"extracted requirements: {extracted_requirements}, tool taget: {tool_target}")


@tool
def canonical_spec_builder_agent(behavioural_model, tool_target):
    """
    Builds a complete canonical performance test specification from the behavioral model.
    Output remains fully tool‑agnostic.
    """
    agent = Agent(system_prompt=canonical_spec_builder_prompt)
    return agent(f"nehavioural model: {behavioural_model}, tool target: {tool_target}")


@tool
def tool_adaptation_agent(canonical_spec, tool_target):
    """
    Adds lightweight tool‑specific adaptation hints to the canonical spec.
    Does not generate scripts or tool syntax.
    """
    agent = Agent(system_prompt=tool_adaptation_prompt)
    return agent(f"canonical spec: {canonical_spec}, tool taget: {tool_target}")


@tool
def spec_validator_agent(canonical_spec, tool_target, tool_adaptation):
    """
    Validates and enriches the canonical spec for completeness and target‑tool compatibility.
    Ensures the spec is ready for deterministic compilation.
    """
    agent = Agent(system_prompt=spec_validator_prompt)
    return agent(f"canonical spec: {canonical_spec}, tool taget: {tool_target}, tool adaptation : {tool_adaptation}")


@tool
def test_summary_agent(canonical_spec, tool_target, tool_adaptation):
    """
    Generates a short plain‑text summary of the canonical performance test spec.
    No tool mentions, no code.
    """
    agent = Agent(system_prompt=performance_test_documentation_prompt)
    return agent(f"canonical spec: {canonical_spec}, tool taget: {tool_target}, tool adaptation : {tool_adaptation}")