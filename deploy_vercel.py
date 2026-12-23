"""Temporary Vercel deploy helper. Reads local env files and does not print secrets."""
import subprocess
import sys

from dotenv import dotenv_values

KEYS = [
    "TWILIO_ACCOUNT_SID",
    "TWILIO_AUTH_TOKEN",
    "TWILIO_PHONE_NUMBER",
    "YOUR_PHONE_NUMBER",
    "OPENAI_API_KEY",
    "ASSISTANT_NAME",
]


def load_values():
    values = {}
    for path in ("voiceagent/.env", ".env"):
        for key, value in dotenv_values(path).items():
            if value:
                values[key] = value
    return values


def main():
    values = load_values()
    npx = "npx.cmd" if sys.platform.startswith("win") else "npx"
    cmd = [npx, "--yes", "vercel", "deploy", "--temporary", "--yes", "--prod"]
    present = []
    for key in KEYS:
        value = (values.get(key) or "").strip()
        if value:
            cmd.extend(["--env", f"{key}={value}"])
            present.append(key)
    print("Deploying with env keys:", ", ".join(present) or "none")
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
