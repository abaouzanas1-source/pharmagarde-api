"""Settings come from environment variables, never from the code."""
import os

APP_VERSION = os.getenv("APP_VERSION", "dev")
STUDENT_ID = os.getenv("STUDENT_ID", "20222022630")
