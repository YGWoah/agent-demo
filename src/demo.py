import sys

from dotenv import load_dotenv

from llm.gemini import GeminiLLM, LLMMessage


def main() -> None:
    load_dotenv()

    prompt = " ".join(sys.argv[1:]) or "Say hello in one short sentence."
    llm = GeminiLLM()
    answer = llm.generate([LLMMessage(role="user", text=prompt)])

    print(answer)


if __name__ == "__main__":
    main()
