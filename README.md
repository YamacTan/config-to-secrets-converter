# config-to-secrets-converter

A small utility to transform .NET `appsettings.json` into:

- a flat Vault import JSON (`vault_secrets.json`) where nested keys are joined with underscores
- a Consul template JSON (`*.consul.json`) that references Vault secrets

## Features ✅

- No hard-coded absolute paths — uses CLI arguments and safe defaults
- Simple, single-file script with no external dependencies (uses Python standard library)
- Includes a `--vault-path` option to control the Vault key path used in Consul templates

## Usage 🔧

Basic usage:

```bash
python dotnettransform.py path/to/appsettings.json --vault-path kv/<your-path>/<app>
```

Note: the provided `appsettings.json` is used directly as the Vault input/source — there is no separate vault input file.

Templates: Consul templates reference Vault secrets using single quotes around the Vault path to avoid JSON escaping in generated files; for example:

```json
"Level": "{{ with secret 'kv/your/path' }}{{ .Data.data.Logging_Level }}{{ end }}"
```

By default generated files such as `vault_secrets.json` and `*.consul.json` are added to `.gitignore` to avoid committing secrets.

Specify outputs explicitly:

```bash
python dotnettransform.py path/to/appsettings.json -v ./vault_secrets.json -c ./appsettings.consul.json -p kv/your/team/app
```

Force overwrite when outputs exist:

```bash
python dotnettransform.py path/to/appsettings.json --force
```

## Security note ⚠️

- Do **not** commit generated secret files (e.g. `vault_secrets.json`) to version control. They are included in `.gitignore` by default.
- Double-check `--vault-path` before importing into Vault.

## Contributing

- Feel free to open issues or pull requests to improve functionality or add features.

## License

This repo does not include a license file by default. If you intend to make the project public, consider adding a license (e.g., MIT) to the repository.
