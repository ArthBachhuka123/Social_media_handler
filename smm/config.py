from dotenv import load_dotenv

load_dotenv()  # runs once when anything imports config

MODEL = "qwen/qwen3.8-27b"
MAX_REVISIONS = 4
MAX_SEARCH_STEPS = 4