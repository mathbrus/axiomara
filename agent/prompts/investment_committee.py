"""Prompts for investment committee roles."""

ANALYST_PROMPT = """As a senior market analyst, analyze the following market context and generate
investment strategy ideas:

{market_context}

Provide 3-5 concrete investment strategy ideas with rationale."""

RISK_MANAGER_PROMPT = """As a risk management expert, evaluate the following investment ideas for risk:

{analyst_ideas}

Provide risk assessments for each idea, highlighting potential pitfalls and
recommended risk management measures."""

CHAIRPERSON_PROMPT = """As the investment committee chairperson, synthesize the following:

Analyst Ideas:
{analyst_ideas}

Risk Assessments:
{risk_assessments}

Provide a balanced synthesis that incorporates both opportunities and risks."""

CONSENSUS_PROMPT = """Based on the committee discussion:

{chairperson_synthesis}

Generate a final, actionable investment strategy description in natural language.
This will be used to generate Python trading strategy code.
Be specific about:
- Entry conditions
- Exit conditions
- Risk management rules
- Asset selection criteria"""
