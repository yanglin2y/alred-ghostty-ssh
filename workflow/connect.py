#!/usr/bin/env python3
"""Alfred Action Script: launch Ghostty and auto-login to selected SSH server."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile

from servers_lib import load_servers, resolve_password


APPLESCRIPT_OPEN_GHOSTTY = r'''
on run argv
    set cmdStr to item 1 of argv
    set openMode to item 2 of argv

    tell application "Ghostty"
        set cfg to new surface configuration
        set command of cfg to cmdStr
        if openMode is "tab" and (count of windows) > 0 then
            set newTab to new tab in front window with configuration cfg
            select tab newTab
        else
            set newWin to new window with configuration cfg
            activate window newWin
        end if
        activate
    end tell
end run
'''


def notify(title: str, message: str) -> None:
    script = (
        f'display notification {json.dumps(message)} '
        f'with title {json.dumps(title)}'
    )
    subprocess.run(["/usr/bin/osascript", "-e", script], check=False)


def write_ephemeral_cred_file(
    name: str,
    user: str,
    host: str,
    port: str,
    password: str,
    extra_args: str,
) -> str:
    """Write SSH credentials to a 0600 temp file (deleted immediately by ssh_login.exp)."""
    fd, path = tempfile.mkstemp(prefix="ghostty_ssh_", suffix=".cred")
    try:
        os.chmod(path, 0o600)
        # Sanitize newlines to keep strict line-based layout
        lines = [
            name.replace("\n", " ").replace("\r", ""),
            user.replace("\n", "").replace("\r", ""),
            host.replace("\n", "").replace("\r", ""),
            port.replace("\n", "").replace("\r", ""),
            extra_args.replace("\n", " ").replace("\r", ""),
            password.replace("\n", "").replace("\r", ""),
        ]
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        if os.path.exists(path):
            os.unlink(path)
        raise
    return path


def launch_in_ghostty(exp_path: str, cred_path: str, open_mode: str) -> None:
    inner_cmd = f"exec /usr/bin/expect {shlex.quote(exp_path)} {shlex.quote(cred_path)}"
    shell_cmd = f"/bin/sh -c {shlex.quote(inner_cmd)}"

    # Prefer Ghostty's native AppleScript API (Ghostty 1.3+ / 1.4+) so we reuse
    # the existing Ghostty instance and support opening in a new tab or window.
    res = subprocess.run(
        ["/usr/bin/osascript", "-e", APPLESCRIPT_OPEN_GHOSTTY, shell_cmd, open_mode],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0:
        return

    # Fallback: launch via macOS `open -na Ghostty.app --args -e ...`
    fallback = subprocess.run(
        [
            "/usr/bin/open",
            "-na",
            "/Applications/Ghostty.app",
            "--args",
            "-e",
            "/usr/bin/expect",
            exp_path,
            cred_path,
        ],
        capture_output=True,
        text=True,
    )
    if fallback.returncode != 0:
        raise RuntimeError(
            f"无法打开 Ghostty。\nAppleScript: {res.stderr.strip()}\nFallback: {fallback.stderr.strip()}"
        )


def main() -> None:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        sys.exit(0)

    raw_arg = sys.argv[1].strip()
    servers = load_servers()
    selected = None
    mode_override = ""

    try:
        payload = json.loads(raw_arg)
        idx = payload.get("index")
        name = payload.get("name", "")
        mode_override = payload.get("mode", "")
        if isinstance(idx, int) and 0 <= idx < len(servers):
            selected = servers[idx]
        else:
            for s in servers:
                if s.name == name:
                    selected = s
                    break
    except json.JSONDecodeError:
        for s in servers:
            if s.name == raw_arg:
                selected = s
                break

    if selected is None:
        notify("Ghostty SSH", f"未找到服务器配置：{raw_arg}")
        sys.exit(1)

    try:
        password = resolve_password(selected.password, account=selected.user)
    except Exception as exc:
        notify("Ghostty SSH", str(exc))
        sys.exit(1)

    workflow_dir = os.path.dirname(os.path.abspath(__file__))
    exp_path = os.path.join(workflow_dir, "ssh_login.exp")
    cred_path = write_ephemeral_cred_file(
        name=selected.name,
        user=selected.user,
        host=selected.host,
        port=selected.port,
        password=password,
        extra_args=selected.extra_args,
    )

    open_mode = mode_override or os.environ.get("open_mode", "tab").strip() or "tab"
    if open_mode not in ("tab", "window"):
        open_mode = "tab"

    try:
        launch_in_ghostty(exp_path, cred_path, open_mode)
    except Exception as exc:
        if os.path.exists(cred_path):
            os.unlink(cred_path)
        notify("Ghostty SSH", str(exc))
        sys.exit(1)


if __name__ == "__main__":
    main()
