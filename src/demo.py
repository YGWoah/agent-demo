import sys

from dotenv import load_dotenv

from agent.agent import Agent
from llm.gemini import GeminiLLM
from tools.files import FILE_TOOLS


def main() -> None:
    load_dotenv()

    prompt = " ".join(sys.argv[1:]) or "Say hello in one short sentence."
    agent = Agent(llm=GeminiLLM(), tools=FILE_TOOLS)
    response = agent.run(prompt)
    print(response.text)


if __name__ == "__main__":
    main()
