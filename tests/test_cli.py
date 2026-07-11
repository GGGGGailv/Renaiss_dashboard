import subprocess

import pytest

from services.renaiss_cli import RenaissCLIClient, RenaissCLICommandError, RenaissCLITimeoutError


def test_rejects_unsafe_token_id() -> None:
    client = RenaissCLIClient()
    with pytest.raises(ValueError):
        client.get_card("101; rm -rf /")


def test_extract_options() -> None:
    help_text = "Options:\n  --json\n  --min-price <price>\n  -n, --limit <count>"
    assert RenaissCLIClient._extract_options(help_text) == {"--json", "--min-price", "-n", "--limit"}


def test_timeout_is_wrapped(monkeypatch) -> None:
    client = RenaissCLIClient(binary="renaiss")
    monkeypatch.setattr(client, "resolve_binary", lambda: "/usr/local/bin/renaiss")

    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd=args[0], timeout=1)

    monkeypatch.setattr(subprocess, "run", fake_run)
    with pytest.raises(RenaissCLITimeoutError):
        client._run(["marketplace"], timeout=1)


def test_nonzero_exit_is_wrapped(monkeypatch) -> None:
    client = RenaissCLIClient(binary="renaiss")
    monkeypatch.setattr(client, "resolve_binary", lambda: "/usr/local/bin/renaiss")
    completed = subprocess.CompletedProcess(["renaiss", "marketplace"], 2, stdout="", stderr="network unavailable")
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: completed)
    with pytest.raises(RenaissCLICommandError):
        client._run(["marketplace"])


def test_build_process_args_uses_resolved_windows_shim_path() -> None:
    resolved = r"C:\Users\demo\AppData\Roaming\npm\renaiss.cmd"
    command = RenaissCLIClient._build_process_args(resolved, ["--version"])
    assert command == [resolved, "--version"]


def test_build_process_args_for_native_executable() -> None:
    command = RenaissCLIClient._build_process_args(
        "/usr/local/bin/renaiss",
        ["marketplace"],
    )
    assert command == ["/usr/local/bin/renaiss", "marketplace"]
