import os
import re
import sys
import subprocess
import ollama
from config import MODEL, WORKSPACE, NUM_CTX


def vibe_code(prompt: str) -> str:
    code_prompt = (
        "Write a clean, self-contained Python script for the task below. "
        "Output ONLY raw Python code inside ```python ... ``` blocks. No explanations.\n"
        f"Task: {prompt}"
    )
    res = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": code_prompt}],
        options={"num_ctx": NUM_CTX, "temperature": 0.2},
    )
    raw = res["message"]["content"]
    match = re.search(r"```python\n(.*?)```", raw, re.DOTALL)
    code = match.group(1).strip() if match else raw.strip()

    filepath = os.path.join(WORKSPACE, "v2_task.py")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(code)

    try:
        proc = subprocess.run([sys.executable, filepath], capture_output=True, text=True, timeout=10)
        output = (proc.stdout + proc.stderr).strip() or "(Executed successfully with no console output)"
        return f"FILE SAVED: {filepath}\n\n--- CODE ---\n{code}\n\n--- OUTPUT ---\n{output}"
    except subprocess.TimeoutExpired:
        return f"FILE SAVED: {filepath}\nExecution timed out (10s limit)."

