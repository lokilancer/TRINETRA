"""One-time pairing. The credential is saved in Windows Credential Manager."""
import getpass
import os
import platform
import socket
import uuid
import httpx
import keyring

def main() -> None:
    if platform.system() != "Windows":
        raise SystemExit("TRINETRA pairing currently supports Windows only.")
    api_url = os.getenv("TRINETRA_API_URL", "").strip().rstrip("/")
    if not api_url.startswith("https://") and not api_url.startswith("http://127.0.0.1"):
        raise SystemExit("Set TRINETRA_API_URL to HTTPS (HTTP is allowed only for local loopback).")
    code = getpass.getpass("Paste the one-time pairing code: ").strip()
    if not code:
        raise SystemExit("A pairing code is required.")
    response = httpx.post(f"{api_url}/v1/pairing/exchange",
        json={"code": code, "device_name": os.getenv("TRINETRA_DEVICE_NAME", socket.gethostname()).strip(),
              "device_key": str(uuid.uuid4())}, timeout=15.0, follow_redirects=False)
    if response.status_code != 200:
        raise SystemExit("Pairing failed. Check that the code is correct and has not expired.")
    result = response.json()
    keyring.set_password("TRINETRA", result["device_id"], result["device_token"])
    print(f"Paired device: {result['device_name']}")
    print(f"Device ID: {result['device_id']}")
    print("Credential saved in Windows Credential Manager. Put the device ID in agent/.env.")

if __name__ == "__main__":
    main()
