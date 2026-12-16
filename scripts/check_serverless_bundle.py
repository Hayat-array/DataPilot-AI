"""Reject heavyweight serverless dependencies before Vercel's 500 MB bundle cap."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = ROOT / "requirements.txt"
# These packages transitively install hundreds of MB to multiple GB of binaries.
BLOCKED = {
    "sentence-transformers", "torch", "tensorflow", "faiss-cpu",
    "langchain", "langchain-community", "langchain-huggingface",
    "matplotlib", "seaborn", "scipy", "numpy", "pandas",
    "transformers", "scikit-learn", "jupyter", "pytest",
    "black", "ruff", "pre-commit",
}
MAX_DEPENDENCY_BYTES = 300 * 1024 * 1024


def check_requirements():
    installed = []
    for raw in REQUIREMENTS.read_text().splitlines():
        stripped = raw.partition("#")[0].strip()
        if not stripped:
            continue
        if stripped.startswith(("-r", "--", ".")):
            raise AssertionError(f"Unexpected requirement directive: {stripped}")
        name = stripped.split("[", 1)[0].split("=", 1)[0].split(">", 1)[0].split("<", 1)[0].split("~", 1)[0].strip().lower().replace("_", "-")
        if name in BLOCKED:
            raise AssertionError(f"{name} must not ship in the Vercel function")
        installed.append(name)
    assert "flask" in installed, "Flask runtime must be present"
    return installed


def check_install_size(target: Path):
    total = sum(path.stat().st_size for path in target.rglob("*") if path.is_file())
    mb = total / 1024 / 1024
    print(f"Uncompressed installed Python dependencies: {mb:.1f} MiB")
    assert total < MAX_DEPENDENCY_BYTES, (
        f"Dependencies alone exceed 300 MiB, leaving too little room "
        f"within Vercel's 500 MB Python function bundle cap."
    )


if __name__ == "__main__":
    print("Production requirements:", ", ".join(check_requirements()))
    if len(sys.argv) > 1:
        check_install_size(Path(sys.argv[1]))
