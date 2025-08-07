import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set your keys
if not os.getenv("SERPER_API_KEY"):
    raise ValueError("SERPER_API_KEY not found. Please set it in the environment variables.")
if not os.getenv("GEMINI_API_KEY"):
    raise ValueError("GEMINI_API_KEY not found. Please set it in the environment variables.")

from crew import ResearchCrew

result = ResearchCrew().crew().kickoff(inputs={
    "research_topic": "The current state and impact of AI in education"
})

print(result)