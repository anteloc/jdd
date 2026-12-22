import subprocess
import sys


def main() -> int:
    """Run the doc tests (`jdd_*.py`) with pytest, which gets all the arguments."""
    # A separate process, because pytest warns about plugins that jdd already imported.
    pytest = [sys.executable, "-m", "pytest", "-o", "python_files=jdd_*.py"]
    return subprocess.call([*pytest, *sys.argv[1:]])


if __name__ == "__main__":
    sys.exit(main())
