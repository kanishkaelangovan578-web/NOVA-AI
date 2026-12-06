
import os
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv(
    "MODEL_NAME",
    "Qwen/Qwen2.5-0.5B-Instruct"
)

MAX_NEW_TOKENS = int(
    os.getenv("MAX_NEW_TOKENS", "400")
)

MAX_INPUT_TOKENS = int(
    os.getenv("MAX_INPUT_TOKENS", "2048")
)

MAX_HISTORY = int(
    os.getenv("MAX_HISTORY", "8")
)

TEMPERATURE = float(
    os.getenv("TEMPERATURE", "0.5")
)

TOP_P = float(
    os.getenv("TOP_P", "0.9")
)

REPETITION_PENALTY = float(
    os.getenv("REPETITION_PENALTY", "1.1")
)

TORCH_THREADS = int(
    os.getenv("TORCH_THREADS", "4")
)
