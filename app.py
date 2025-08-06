import chainlit as cl
from chainlit import on_message, Message
from agents import Runner
from agent_logic import banking_agent, UserContext, fallback_senior_consultant

@cl.on_chat_start
async def start():
    await cl.Message("👋 Welcome to the Banking AI Assistant! Ask about investment, planning or request a senior consultant").send()

@cl.on_message
async def handle_message(message: Message):
    # Define user context (customize this for real users)
    user_ctx = UserContext(
        user_id="user-2002",
        subscription_tier="premium",  # Try "free", "premium", "enterprise"
        region="US",
        wants_senior_consultant=True  # Should be a boolean, not a string
    )

    fallback = await fallback_senior_consultant(user_ctx, message.content)

    if fallback:
        await cl.Message(content=fallback).send()

    # Use the Runner to run the agent properly
    # runner = Runner(agent=banking_agent)
    result = await Runner.run(banking_agent,input=message.content, context=user_ctx)

    await Message(content=result.final_output).send()