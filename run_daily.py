from datetime import datetime
from pathlib import Path
import subprocess
import sys

BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "pipeline.log"


def write_log(message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def run_script(script_name: str) -> bool:
    script_path = BASE_DIR / script_name
    write_log(f"Starting {script_name}...")
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.stdout:
        write_log(f"{script_name} STDOUT:\n{result.stdout.strip()}")
    if result.stderr:
        write_log(f"{script_name} STDERR:\n{result.stderr.strip()}")

    if result.returncode != 0:
        write_log(f"ERROR: {script_name} exited with code {result.returncode}.")
        return False

    write_log(f"Finished {script_name} successfully.")
    return True


def main() -> None:
    write_log("=== Daily LinkedIn Pipeline Started ===")
    if not run_script("generate_post.py"):
        write_log("=== Pipeline Stopped: Generation Failed ===")
        return

    if not run_script("publish_post.py"):
        write_log("=== Pipeline Stopped: Publishing Failed ===")
        return

    write_log("=== Daily LinkedIn Pipeline Completed ===")


if __name__ == "__main__":
    main()