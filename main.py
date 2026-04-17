import subprocess
import sys
import re
import time

import requests

VLLM_URL = "http://localhost:8000/v1/chat/completions"
MODEL_NAME = "Qwen/Qwen3-Coder-Next"

PROMPT = (
    "You're senior bash developer, your task is to write a rock-paper-scissors game "
    "ih bash. The script randomly picks rock, paper or scissors, then recieves action "
    "from user and returns the result. With probability of 30% bot will cheat "
    "(automatical win). This also muыt be displayed as output. Your answermus "
    "contain just bash code and nothing else. No markdown fences, no explanations, "
    "no comments outside the script."
)

SCRIPT_PATH = "/tmp/game.sh"


def wait_for_vllm(timeout: int = 600) -> None:
    """Block until vLLM health endpoint responds."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get("http://localhost:8000/health", timeout=5)
            if r.status_code == 200:
                print("[main] vLLM is ready.")
                return
        except requests.ConnectionError:
            pass
        time.sleep(5)
    sys.exit("[main] vLLM did not become ready in time.")


def query_model() -> str:
    """Send the fixed prompt and return the raw assistant text."""
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": "You are a senior bash developer. Respond ONLY with a bash script. No markdown fences, no explanations, no comments outside the script."},
            {"role": "user", "content": PROMPT},
        ],
        "temperature": 1.0,
        "top_p": 0.95,
        "max_tokens": 4096,
    }
    resp = requests.post(VLLM_URL, json=payload, timeout=300)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def extract_bash(text: str) -> str:
    """Strip markdown code fences if the model wraps the script."""
    match = re.search(r"```(?:bash|sh)?\n(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def main() -> None:
    wait_for_vllm()

    print("[main] Sending prompt to the model...")
    raw = query_model()
    script = extract_bash(raw)

    print(f"[main] Writing script to {SCRIPT_PATH}")
    with open(SCRIPT_PATH, "w") as f:
        f.write(script + "\n")

    print("[main] Executing script...\n")
    proc = subprocess.run(["bash", SCRIPT_PATH], stdin=sys.stdin)
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
