import os
from dotenv import load_dotenv,find_dotenv
from agents import Agent, function_tool, RunContextWrapper, set_tracing_disabled, OpenAIChatCompletionsModel
from openai import AsyncOpenAI
from pydantic import BaseModel

_= load_dotenv(find_dotenv())

gemini_api_key= os.getenv("GEMINI_API_KEY")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",    
)
set_tracing_disabled(disabled=False)

"""
Modular Chainlit Banking Assistant app

Example Prompt Usage
“Give me investment advice for US market.”

“I’d like to talk to a senior consultant about my wealth management.”

Based on your user tier and flags:

Only enterprise users get senior consultant responses.

premium or enterprise users in US/EU get investment advice

"""

#-------------- Context ------------ 
class UserContext(BaseModel):
    user_id: str
    subscription_tier: str # free, premium, enterprise
    region: str # e.g US, EU, ASIA
    wants_senior_consultant: bool = False # Triggers if they *ask* for Senior help

# ------------ Permissions -----------

def allow_senior_consultant(context: RunContextWrapper, agent: Agent) ->bool:
    return(
        context.context.subscription_tier == "enterprise" 
        and context.context.wants_senior_consultant
    )

def allow_investment_tool(context: RunContextWrapper, agent: Agent) -> bool:
    return context.context.subscription_tier in ["premium", "enterprise"] and context.context.region in ["US", "EU"]

# ----------- Tools -------------
@function_tool(is_enabled=allow_investment_tool)
async def give_investment_advice(region:str) -> str:
    """
    """
    return f"Based on {region} trends, consider diversified ETF's and treasury bonds "

@function_tool(is_enabled=allow_senior_consultant)
async def senior_consultant_response(question: str) -> str:
    return f"🧠 Senior Consultant: After reviewing your case — '{question}' — we suggest rebalancing with a risk-hedged approach."

# --------- escalation Logic ---------
async def fallback_senior_consultant(context: UserContext, input:str) -> str:
    if context.subscription_tier == "Premium" and context.requested_senior:
        return(
            "⚠️ Senior Consultant services are available only to Enterprise members.\n"
            " Would yo like us to connect via email or schedule a premium "
        )
    elif context.subscription_tier == "free" and context.requested_senior:
        return "❌ Senior Consultant access is not available on the free plan "
    return ""

# ------------ Agent ---------------

banking_agent = Agent(
    name="BankingAssistant",
    instructions="You're a tier based financial agent. Use tools based on the user's plan and region. Offer fallbacks when needed.",
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
    tools=[give_investment_advice, senior_consultant_response]
)