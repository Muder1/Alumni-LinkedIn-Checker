
import subprocess

TASK_NAME = "LinkedIn Alumni Monitor"

result = subprocess.run(
    [
        "schtasks",
        "/Delete",
        "/TN", TASK_NAME,
        "/F"
    ],
    capture_output=True,
    text=True
)

if result.returncode == 0:
    print("✓ Scheduled task removed.")
else:
    print("✗ Failed to remove scheduled task.")
    print(result.stderr or result.stdout)
