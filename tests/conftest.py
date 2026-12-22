import os
import socket
import sys
import threading
import time
import urllib.request
import pytest
import uvicorn
from app.main import app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for_health(url: str, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=1.0) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError(f"Server did not become healthy at {url}/health")


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict) -> dict:
    """Enable deterministic WebGL 2 rendering across macOS Metal and Linux CI SwiftShader."""
    extra_args = [
        "--enable-webgl",
        "--ignore-gpu-blocklist",
        "--enable-unsafe-swiftshader",
    ]
    if sys.platform.startswith("linux"):
        extra_args.extend([
            "--use-gl=angle",
            "--use-angle=swiftshader",
        ])
    return {
        **browser_type_launch_args,
        "args": [*browser_type_launch_args.get("args", []), *extra_args],
    }


@pytest.fixture(scope="session")
def live_server_url() -> str:
    """Use external LIVE_SERVER_URL in CI, or spin up an ephemeral local uvicorn server."""
    external = os.getenv("LIVE_SERVER_URL")
    if external:
        _wait_for_health(external)
        yield external
        return

    port = _find_free_port()
    url = f"http://127.0.0.1:{port}"
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        _wait_for_health(url)
        yield url
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)
