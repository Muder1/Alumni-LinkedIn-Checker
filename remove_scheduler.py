import subprocess

TASK_NAME = "LinkedIn Alumni Monitor"

subprocess.run([
    "schtasks",
    "/Delete",
    "/TN", TASK_NAME,
    "/F"
])

print("✓ Scheduled task removed.")