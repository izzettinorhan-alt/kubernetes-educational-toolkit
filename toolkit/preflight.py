"""Check executable discovery for the Docker-based lab; no cluster calls."""
import json
import shutil
import sys


def inspect_tools(names=("docker", "kind", "kubectl"), finder=shutil.which):
    return {name: finder(name) for name in names}


def all_present(results):
    return bool(results) and all(results.values())


def main():
    results = inspect_tools()
    print(json.dumps(results, indent=2))
    return 0 if all_present(results) else 1


if __name__ == "__main__":
    sys.exit(main())
