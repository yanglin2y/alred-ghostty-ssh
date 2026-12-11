#!/usr/bin/env python3
"""Alfred Script Filter: list configured SSH servers for Ghostty."""

from __future__ import annotations

import json
import os
import sys

from servers_lib import load_servers


def main() -> None:
    servers = load_servers()
    items = []

    if not servers:
        items.append(
            {
                "title": "未配置任何 SSH 服务器",
                "subtitle": "请打开 Alfred 偏好设置 → Workflows → Ghostty SSH → Configure Workflow 添加服务器",
                "valid": False,
            }
        )
    else:
        for idx, srv in enumerate(servers):
            auth_tag = (
                "🔑 钥匙串密码"
                if srv.password.startswith("keychain:")
                else ("🔒 自动密码登录" if srv.password else "🗝️ SSH 密钥登录")
            )
            sub_parts = [srv.target_display, auth_tag]
            if srv.note:
                sub_parts.append(srv.note)
            subtitle = "  ·  ".join(sub_parts)

            payload_default = json.dumps({"index": idx, "name": srv.name, "mode": ""})
            payload_window = json.dumps(
                {"index": idx, "name": srv.name, "mode": "window"}
            )
            payload_tab = json.dumps({"index": idx, "name": srv.name, "mode": "tab"})

            items.append(
                {
                    "uid": f"ghostty-ssh-{srv.name}",
                    "title": srv.name,
                    "subtitle": subtitle,
                    "arg": payload_default,
                    "autocomplete": srv.name,
                    "match": f"{srv.name} {srv.user} {srv.host} {srv.port} {srv.note}",
                    "mods": {
                        "cmd": {
                            "valid": True,
                            "arg": payload_window,
                            "subtitle": f"在 Ghostty 新窗口连接 {srv.target_display}",
                        },
                        "alt": {
                            "valid": True,
                            "arg": payload_tab,
                            "subtitle": f"在 Ghostty 新标签页连接 {srv.target_display}",
                        },
                    },
                }
            )

    print(json.dumps({"items": items}, ensure_ascii=False))


if __name__ == "__main__":
    main()
