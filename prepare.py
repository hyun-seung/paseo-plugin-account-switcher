"""Prepare a synthetic real-daemon UI fixture without changing an existing daemon."""
import json
from pathlib import Path
import shutil
import sys

checkout = Path(sys.argv[1]).resolve()
qa_root = Path(sys.argv[2]).resolve()
qa_root.mkdir(mode=0o700)
qa_daemon = qa_root / "daemon"
qa_daemon.mkdir(mode=0o700)
qa_plugin = qa_root / "plugin"
qa_plugin.mkdir()
(qa_plugin / "server").mkdir()
(qa_plugin / "shared").mkdir()
for relative in ("server/paseo-usage.ts", "server/store.ts", "server/files.ts", "shared/contracts.ts"):
    shutil.copy2(checkout / relative, qa_plugin / relative)
bundle = Path(__file__).resolve().parent
shutil.copy2(bundle / "fixture-state.json", qa_daemon / "fixture-state.json")
(qa_plugin / "paseo-plugin.json").write_text(json.dumps({
    "id": "usage-regression-qa", "requirements": {"paseo": ">=0.11.0"}
}))
shutil.copy2(bundle / "index.server.ts", qa_plugin / "index.server.ts")
(qa_daemon / "config.json").write_text(json.dumps({
    "version": 1,
    "pluginsEnabled": False,
    "daemon": {"listen": "127.0.0.1:6879", "relay": {"enabled": False}},
    "features": {"webUi": {"enabled": True}},
    "agents": {"providers": {provider: {"enabled": False} for provider in (
        "claude", "codex", "opencode", "pi", "omp", "copilot", "cursor", "antigravity", "muse"
    )}},
}, indent=2))
(qa_root / "run-daemon.py").write_text('''import os, subprocess, sys
from pathlib import Path
qa_root = Path(__file__).resolve().parent
qa_user = qa_root / "isolated-user"
qa_user.mkdir(mode=0o700, exist_ok=True)
qa_env = {
    "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
    "HOME": str(qa_user), "USER": "paseo-qa", "SHELL": "/bin/sh",
    "PASEO_HOME": str(qa_root / "daemon"),
    "PASEO_WEB_UI_ENABLED": "true", "PASEO_RELAY_ENABLED": "false",
}
raise SystemExit(subprocess.call([sys.argv[1], "daemon", "run", "--home", str(qa_root / "daemon")], env=qa_env))
''')
print(f"Prepared {qa_root}; plugins remain disabled until explicit consent.")
