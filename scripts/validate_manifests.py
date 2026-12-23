"""Validate YAML/JSON syntax and basic Kubernetes manifest shape. CI entry point."""
import json, sys
from pathlib import Path

def main() -> int:
    try:
        import yaml
    except ImportError:
        print("PyYAML required: pip install pyyaml"); return 2
    root = Path(__file__).resolve().parent.parent
    errors, checked = [], 0
    for path in sorted(root.rglob("*")):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.suffix == ".json":
            checked += 1
            try: json.loads(path.read_text())
            except Exception as exc: errors.append(f"{path.relative_to(root)}: {exc}")
        elif path.suffix in {".yml", ".yaml"}:
            checked += 1
            try:
                docs = list(yaml.safe_load_all(path.read_text()))
            except Exception as exc:
                errors.append(f"{path.relative_to(root)}: {exc}"); continue
            if "manifests" in path.parts and path.name != "kustomization.yaml":
                for doc in docs:
                    if isinstance(doc, dict) and doc.get("kind") and not doc.get("apiVersion"):
                        errors.append(f"{path.relative_to(root)}: kind without apiVersion")
    print(f"Checked {checked} JSON/YAML files.")
    if errors:
        print("\n".join(errors)); return 1
    print("All manifests, rules and dashboards parse cleanly.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
