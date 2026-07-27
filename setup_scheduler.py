import subprocess
from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).parent.resolve()
PYTHON_EXE = sys.executable
MAIN_SCRIPT = PROJECT_DIR / "main.py"

TASK_NAME = "LinkedIn Alumni Monitor"

command = (
    f'"{PYTHON_EXE}" "{MAIN_SCRIPT}"'
)

schtasks_command = [
    "schtasks",
    "/Create",
    "/TN", TASK_NAME,
    "/TR", command,
    "/SC", "ONLOGON",
    "/RL", "LIMITED",
    "/F"
]

try:
    subprocess.run(schtasks_command, check=True)
    print("✓ Startup task created successfully.")
    print(f"Task Name : {TASK_NAME}")
except subprocess.CalledProcessError as e:
    print("Failed to create scheduled task.")
    print(e)