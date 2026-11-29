
import csv
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


TASK_NAME = "LinkedIn Alumni Monitor"

PROJECT_DIR = Path(__file__).resolve().parent
MAIN_SCRIPT = PROJECT_DIR / "main.py"
PYTHON_EXE = Path(sys.executable).resolve()

NS = "http://schemas.microsoft.com/windows/2004/02/mit/task"
ET.register_namespace("", NS)


def tag(name):
    return f"{{{NS}}}{name}"


def get_current_user_sid():
    """Get the Windows SID of the current user."""
    result = subprocess.run(
        ["whoami", "/user", "/fo", "csv", "/nh"],
        capture_output=True,
        text=True,
        check=True,
    )

    row = next(csv.reader([result.stdout.strip()]))
    return row[1]


def create_task_xml(user_sid):
    root = ET.Element(tag("Task"), {"version": "1.4"})

    registration = ET.SubElement(root, tag("RegistrationInfo"))
    ET.SubElement(registration, tag("Description")).text = (
        "Automatically runs the LinkedIn Alumni Monitor at user logon."
    )

    triggers = ET.SubElement(root, tag("Triggers"))
    logon = ET.SubElement(triggers, tag("LogonTrigger"))
    ET.SubElement(logon, tag("Enabled")).text = "true"
    ET.SubElement(logon, tag("UserId")).text = user_sid

    principals = ET.SubElement(root, tag("Principals"))
    principal = ET.SubElement(
        principals, tag("Principal"), {"id": "Author"}
    )
    ET.SubElement(principal, tag("UserId")).text = user_sid
    ET.SubElement(principal, tag("LogonType")).text = "InteractiveToken"
    ET.SubElement(principal, tag("RunLevel")).text = "LeastPrivilege"

    settings = ET.SubElement(root, tag("Settings"))
    ET.SubElement(settings, tag("MultipleInstancesPolicy")).text = "IgnoreNew"
    ET.SubElement(settings, tag("StartWhenAvailable")).text = "true"
    ET.SubElement(settings, tag("DisallowStartIfOnBatteries")).text = "false"
    ET.SubElement(settings, tag("StopIfGoingOnBatteries")).text = "false"
    ET.SubElement(settings, tag("ExecutionTimeLimit")).text = "PT0S"
    ET.SubElement(settings, tag("Enabled")).text = "true"

    actions = ET.SubElement(
        root, tag("Actions"), {"Context": "Author"}
    )
    action = ET.SubElement(actions, tag("Exec"))

    ET.SubElement(action, tag("Command")).text = str(PYTHON_EXE)
    ET.SubElement(action, tag("Arguments")).text = f'"{MAIN_SCRIPT}"'
    ET.SubElement(action, tag("WorkingDirectory")).text = str(PROJECT_DIR)

    return ET.tostring(
        root,
        encoding="utf-16",
        xml_declaration=True,
    )


def setup_scheduler():
    if not MAIN_SCRIPT.exists():
        print(f"ERROR: main.py not found at {MAIN_SCRIPT}")
        return

    if not PYTHON_EXE.exists():
        print(f"ERROR: Python executable not found at {PYTHON_EXE}")
        return

    try:
        user_sid = get_current_user_sid()
        xml_data = create_task_xml(user_sid)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".xml", delete=False
            ) as temp_file:
                temp_file.write(xml_data)
                temp_path = temp_file.name

            result = subprocess.run(
                [
                    "schtasks",
                    "/Create",
                    "/TN",
                    TASK_NAME,
                    "/XML",
                    temp_path,
                    "/F",
                ],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                print("\nTask Scheduler setup successful!")
                print(f"Task name: {TASK_NAME}")
                print("Trigger: At Windows user logon")
                print(f"Python: {PYTHON_EXE}")
                print(f"Project directory: {PROJECT_DIR}")
                print("\nYou can now run your project manually or")
                print("let Windows launch it at user logon.")
            else:
                print("ERROR: Could not create scheduled task.")
                print(result.stderr or result.stdout)

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

    except subprocess.CalledProcessError as error:
        print("ERROR: Could not retrieve Windows user SID.")
        print(error)

    except Exception as error:
        print(f"Unexpected error: {error}")


if __name__ == "__main__":
    setup_scheduler()
