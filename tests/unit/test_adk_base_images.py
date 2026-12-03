import tomllib
from pathlib import Path

ADK_BASE = (
    "ghcr.io/tesserix/base-python-adk-3.14:weekly@"
    "sha256:4e2cfad68393fcde2d7793fc2d1819f526b40150bea8b0af3f650e5eca785deb"
)
ADK_VERSION = "0.54.1"
ADK_RELEASE_COMMIT = "508b538acfb009ce46c8ba2b7e5c6110eb94df41"


def test_agent_images_use_the_verified_adk_base() -> None:
    for dockerfile in ("Dockerfile", "Dockerfile.runner", "Dockerfile.sre"):
        source = Path(dockerfile).read_text()

        assert ADK_BASE in source
        assert "python:3.12-slim" not in source
        assert "kit unavailable" not in source
        assert "python -m pip check" in source
        assert f"m.version('tesserix-adk') == '{ADK_VERSION}'" in source


def test_kit_extra_pins_the_same_adk_release() -> None:
    project = Path("pyproject.toml").read_text()

    assert f"agent-development-kit@{ADK_RELEASE_COMMIT}" in project
    assert f"agent-development-kit@v{ADK_VERSION}" not in project


def test_application_dependencies_preserve_the_adk_base_constraints() -> None:
    project = tomllib.loads(Path("pyproject.toml").read_text())
    dependencies = set(project["project"]["dependencies"])

    assert {
        "google-genai==2.34.0",
        "opentelemetry-api==1.45.2",
        "opentelemetry-sdk==1.45.2",
        "opentelemetry-exporter-otlp-proto-http==1.45.2",
    } <= dependencies


def test_main_ci_installs_the_adk_extra_fail_closed() -> None:
    workflow = Path(".github/workflows/ci.yaml").read_text()

    assert workflow.count('pip install -e ".[dev,kit]"') == 2
    assert workflow.count("GIT_CONFIG_KEY_0") == 2


def test_sre_ci_installs_the_adk_extra_fail_closed() -> None:
    workflow = Path(".github/workflows/sre-build.yaml").read_text()

    assert workflow.count('pip install -e ".[dev,kit]"') == 2
    assert workflow.count("GIT_CONFIG_KEY_0") == 2
