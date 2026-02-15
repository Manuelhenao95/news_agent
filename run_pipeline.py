"""
run_pipeline.py – Standalone entrypoint for The Architect agent.

Can be run locally or deployed as a Google Cloud Function.
Usage:
    python run_pipeline.py
"""

import asyncio
import os
import sys

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv

load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from the_architect.agent import root_agent


TRIGGER_MESSAGE = """
Execute your full intelligence report pipeline now.

Today's date: use your current date awareness.

Follow your 7-step workflow:
1. Plan search queries for all 4 content pillars
2. Search & collect from web, arXiv, and newsletters
3. Curate findings and check memory for duplicates
4. Validate against policies (score > 8, max 5 items)
5. Synthesize the deep dives with architecture analysis and analogies
6. Assemble the full HTML email using the template
7. Send the email and persist all reported items

Go.
"""


async def run_agent():
    """Execute the full agent pipeline."""
    session_service = InMemorySessionService()

    runner = Runner(
        agent=root_agent,
        app_name="the_architect_app",
        session_service=session_service,
    )

    # Create a new session
    session = await session_service.create_session(
        app_name="the_architect_app",
        user_id="pipeline_trigger",
    )

    print("🏗️  The Architect is booting up...")
    print("=" * 50)

    # Send the trigger message
    user_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=TRIGGER_MESSAGE)],
    )

    final_response = ""
    async for event in runner.run_async(
        user_id="pipeline_trigger",
        session_id=session.id,
        new_message=user_message,
    ):
        # Log tool calls for progress visibility
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "function_call") and part.function_call:
                    print(f"  🔧 Calling: {part.function_call.name}")
                if hasattr(part, "function_response") and part.function_response:
                    print(f"  ✅ Result:  {part.function_response.name}")

        if event.is_final_response():
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        final_response += part.text
                        print(part.text)

    print("\n" + "=" * 50)
    print("✅ The Architect has completed the pipeline.")
    return final_response


# Cloud Function entrypoint
def main(request=None):
    """Google Cloud Function entrypoint."""
    result = asyncio.run(run_agent())
    return {"status": "completed", "response_length": len(result)}


if __name__ == "__main__":
    asyncio.run(run_agent())
