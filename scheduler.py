import json
import os
from pathlib import Path
from datetime import date
from config import BATCH_SIZE

STATE_FILE = Path("state.json")


def load_state():

    if STATE_FILE.exists():
        with open(STATE_FILE, "r") as f:
            state = json.load(f)

    else:
        state = {
            "last_run": "",
            "next_index": 0,
            "profiles_completed_today": 0,
        }

    today = date.today().isoformat()

    if (state["profiles_completed_today"] == BATCH_SIZE and state["last_run"] != today):
        state["profiles_completed_today"] = 0
        save_state(state)

    return state


def save_state(state):

    with open(STATE_FILE.with_suffix(".tmp"), "w") as f:
        json.dump(state, f)

    os.replace(STATE_FILE.with_suffix(".tmp"), STATE_FILE)

def should_run_today():

    return get_profiles_completed_today() < BATCH_SIZE


def get_next_index():

    return load_state()["next_index"]


def get_profiles_completed_today():

    return load_state()["profiles_completed_today"]


def mark_profile_completed():

    state = load_state()
    print("Before:", state)
    state["next_index"] += 1
    state["profiles_completed_today"] += 1
    print("After:", state)

    save_state(state)


def skip_profile():

    state = load_state()

    state["next_index"] += 1

    save_state(state)


def finish_day():

    state = load_state()

    state["last_run"] = date.today().isoformat()

    save_state(state)


def reset_if_end(total_profiles):

    state = load_state()

    if state["next_index"] >= total_profiles:

        state["next_index"] = 0

        save_state(state)