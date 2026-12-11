#!/usr/bin/env python3
"""Shared server configuration parser for Ghostty SSH Alfred Workflow."""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from typing import List


DEFAULT_SERVERS_CONFIG = """# 每行一台服务器，格式如下（用 | 分隔，# 开头为注释）：
# 别名 | 用户名@主机[:端口] | 密码(留空走SSH密钥，或写 keychain:服务名) | 备注(可选)
test | root@192.168.1.100:22 | your_password | 测试服务器（请修改为你的真实信息）
"""


@dataclass
class ServerEntry:
    name: str
    user: str
    host: str
    port: str = "22"
    password: str = ""
    note: str = ""
    extra_args: str = ""

    @property
    def target_display(self) -> str:
        base = f"{self.user}@{self.host}" if self.user else self.host
        return f"{base}:{self.port}" if self.port and self.port != "22" else base


def _parse_endpoint(endpoint: str) -> tuple[str, str, str]:
    """Parse [user@]host[:port] into (user, host, port)."""
    endpoint = endpoint.strip()
    user = ""
    host_port = endpoint
    if "@" in endpoint:
        user, host_port = endpoint.rsplit("@", 1)

    port = "22"
    host = host_port
    # Handle IPv6 like [::1]:2222
    m_v6 = re.match(r"^\[([^\]]+)\](?::(\d+))?$", host_port)
    if m_v6:
        host = m_v6.group(1)
        if m_v6.group(2):
            port = m_v6.group(2)
    elif ":" in host_port:
        h, p = host_port.rsplit(":", 1)
        if p.isdigit():
            host, port = h, p

    return user.strip(), host.strip(), port.strip() or "22"


def parse_servers(raw_text: str) -> List[ServerEntry]:
    """Parse servers from either JSON or pipe-delimited lines."""
    text = (raw_text or "").strip()
    if not text:
        return []

    # Optional JSON format support
    if text.startswith("[") or text.startswith("{"):
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                data = data.get("servers", [data])
            entries: List[ServerEntry] = []
            for item in data:
                if not isinstance(item, dict):
                    continue
                name = str(item.get("name", "")).strip()
                host = str(item.get("host", "")).strip()
                user = str(item.get("user", "")).strip()
                port = str(item.get("port", "22")).strip() or "22"
                if not host and "endpoint" in item:
                    u, h, p = _parse_endpoint(str(item["endpoint"]))
                    user = user or u
                    host = h
                    port = p
                if not name or not host:
                    continue
                entries.append(
                    ServerEntry(
                        name=name,
                        user=user,
                        host=host,
                        port=port,
                        password=str(item.get("password", "")),
                        note=str(item.get("note", "")).strip(),
                        extra_args=str(item.get("extra_args", "")).strip(),
                    )
                )
            return entries
        except json.JSONDecodeError:
            pass

    # Default pipe-delimited format:
    # name | user@host[:port] | password | note | extra_args
    entries = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 2:
            continue
        name = parts[0]
        user, host, port = _parse_endpoint(parts[1])
        if not name or not host:
            continue
        password = parts[2] if len(parts) >= 3 else ""
        note = parts[3] if len(parts) >= 4 else ""
        extra_args = parts[4] if len(parts) >= 5 else ""
        entries.append(
            ServerEntry(
                name=name,
                user=user,
                host=host,
                port=port,
                password=password,
                note=note,
                extra_args=extra_args,
            )
        )
    return entries


def load_servers() -> List[ServerEntry]:
    """Load servers from Alfred workflow configuration variable."""
    raw = os.environ.get("servers_config", "")
    if not raw.strip():
        raw = DEFAULT_SERVERS_CONFIG
    return parse_servers(raw)


def resolve_password(password_spec: str, account: str = "") -> str:
    """Resolve raw password or macOS Keychain reference (keychain:<service>)."""
    if not password_spec:
        return ""
    if password_spec.startswith("keychain:"):
        service = password_spec[len("keychain:") :].strip()
        if not service:
            return ""
        cmd = ["security", "find-generic-password", "-s", service, "-w"]
        if account:
            cmd_with_acct = [
                "security",
                "find-generic-password",
                "-a",
                account,
                "-s",
                service,
                "-w",
            ]
            res = subprocess.run(cmd_with_acct, capture_output=True, text=True)
            if res.returncode == 0:
                return res.stdout.rstrip("\r\n")
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            return res.stdout.rstrip("\r\n")
        raise RuntimeError(f"无法从钥匙串读取服务 '{service}' 的密码，请检查是否已添加")
    return password_spec
