"""Settings come from environment variables, never from the code."""
import os

APP_VERSION = os.getenv("APP_VERSION", "dev")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
STUDENT_ID = os.getenv("STUDENT_ID", "20222022630")
