"""dotnettransformer: generate Vault import JSON and Consul template from .NET appsettings.json

This script transforms a nested appsettings.json into:
- a flat Vault import JSON (key names joined with underscores)
- a Consul template JSON referencing Vault secrets

Usage:
  python dotnettransform.py input/appsettings.json --vault-path kv/<your-path>/<app>

Notes:
  - Avoid committing generated secrets (see .gitignore)
"""

import json
import argparse
from pathlib import Path
import logging
import sys

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")

def flatten_for_vault(data, parent_key=''):
    flat = {}
    for k, v in data.items():
        new_key = f"{parent_key}_{k}" if parent_key else k
        if isinstance(v, dict):
            flat.update(flatten_for_vault(v, new_key))
        else:
            flat[new_key] = v
    return flat

def build_consul_template(data, vault_path, parent_key=''):
    templated = {}
    for k, v in data.items():
        new_key = f"{parent_key}_{k}" if parent_key else k
        if isinstance(v, dict):
            templated[k] = build_consul_template(v, vault_path, new_key)
        else:
            templated[k] = f"{{{{ with secret '{vault_path}' }}}}{{{{ .Data.data.{new_key} }}}}{{{{ end }}}}"
    return templated

def generate_files(input_file, vault_output, consul_output, vault_path, indent=4):
    with open(input_file, 'r') as f:
        config = json.load(f)

    vault_data = flatten_for_vault(config)
    consul_data = build_consul_template(config, vault_path)

    with open(vault_output, 'w') as f:
        json.dump(vault_data, f, indent=indent)

    with open(consul_output, 'w') as f:
        json.dump(consul_data, f, indent=indent)

    logging.info("Vault import file written: %s", vault_output)
    logging.info("Consul template file written: %s", consul_output)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate Vault import JSON and Consul template from .NET appsettings.json"
    )
    parser.add_argument("input", help="Path to input appsettings.json")
    parser.add_argument("--vault-output", "-v", help="Path for Vault JSON file (default: input folder/vault_secrets.json)")
    parser.add_argument("--consul-output", "-c", help="Path for Consul JSON file (default: input folder/<name>.consul.json)")
    parser.add_argument("--vault-path", "-p", default="kv/<your-path>/<app>", help="Vault path used in Consul template")
    parser.add_argument("--force", "-f", action="store_true", help="Overwrite output files if they exist")
    parser.add_argument("--indent", "-i", type=int, default=4, help="JSON indent spaces")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        logging.error("Input file not found: %s", input_path)
        sys.exit(1)

    vault_output = Path(args.vault_output) if args.vault_output else input_path.parent / "vault_secrets.json"
    consul_output = Path(args.consul_output) if args.consul_output else input_path.parent / f"{input_path.stem}.consul.json"

    if (vault_output.exists() or consul_output.exists()) and not args.force:
        logging.error("One or more output files already exist. Use --force to overwrite.")
        sys.exit(1)

    generate_files(str(input_path), str(vault_output), str(consul_output), args.vault_path, indent=args.indent)