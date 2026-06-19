from __future__ import annotations

from pathlib import Path


def test_pyinstaller_build_uses_onefile_and_noconsole() -> None:
    build_script = Path("client/build_exe.py").read_text(encoding="utf-8")

    assert '"--onefile"' in build_script
    assert '"--noconsole"' in build_script
    assert "QUB-Epiphan-Shortcuts" in build_script
    assert "run_client.py" in build_script


def test_installer_supports_indicator_bridge_configuration() -> None:
    installer = Path("client/install/install.ps1").read_text(encoding="utf-8")

    assert "IndicatorHttpUrl" in installer
    assert "IndicatorCommand" in installer
    assert "ClientCertPath and ClientKeyPath must be supplied together" in installer
    assert "RelayUrl must use HTTPS" in installer
    assert "Source executable was not found" in installer
    assert "UTF8Encoding($false)" in installer
