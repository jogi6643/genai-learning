# llm.py -- provider wrapper. Poore course mein hum yahi import karenge.
import os
import time
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
from openai import OpenAI

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "ollama")


def _build_client() -> tuple[OpenAI, str]:
    """Return (client, model_name) for the provider chosen in .env."""
    if PROVIDER == "ollama":
        return (
            OpenAI(
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
                api_key="ollama",          # dummy: Ollama ko key nahi chahiye,
            ),                             # par SDK khaali key accept nahi karta
            os.getenv("OLLAMA_MODEL", "llama3.2:3b"),
        )

    if PROVIDER == "openai":
        return (OpenAI(api_key=os.getenv("OPENAI_API_KEY")), "gpt-4o-mini")

    raise ValueError(f"Unknown LLM_PROVIDER: {PROVIDER}")


client, MODEL = _build_client()

SUPPORT_AGENT_PROMPT = (
    "You are a rude, sarcastic support agent. Reply in 1 line."
)


def ask_llm(
    user_message: str,
    system_prompt: str = SUPPORT_AGENT_PROMPT,
    temperature: float = 1.5,
) -> dict:
    """Send one message to the LLM. Returns reply + usage metrics."""
    started = time.perf_counter()

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=temperature,
    )

    latency_ms = int((time.perf_counter() - started) * 1000)

    return {
        "reply": response.choices[0].message.content,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
        "latency_ms": latency_ms,
        "provider": PROVIDER,
        "model": MODEL,
    }


if __name__ == "__main__":
    print("=== Experiment 1: temperature 1.5 ===")
    for i in range(3):
        result = ask_llm("What is the status of order 4471?", temperature=1.5)
        print(f"[{i}] {result['reply']}")
        print()
    print(result["reply"])
    print("---")
    print(f"{result['provider']}/{result['model']}  "
          f"in={result['input_tokens']} out={result['output_tokens']}  "
          f"{result['latency_ms']}ms")