# envparity

Check your `.env` files against `.env.example` and fail CI when they drift.
**Zero dependencies. Never prints secret values.**

## Why

Missing or stale environment variables cause "works on my machine" failures.
`envparity` compares *key names only*, so it is safe to run in CI logs.

## Install

```bash
pip install envparity          # or: pipx install envparity
# or just copy envparity.py - it is a single file with no dependencies
```

## Usage

```bash
envparity                              # .env vs .env.example
envparity .env.production -e .env.example
envparity .env .env.test --strict      # also fail on keys not in the template
envparity --require-values -i DEBUG    # fail on empty values, skip DEBUG
envparity --json                       # machine-readable output
```

Example output:

```
.env vs .env.example
  missing (2): DATABASE_URL, SECRET_KEY
  extra (1): OLD_FLAG
```

Exit codes: `0` OK, `1` differences found, `2` file or usage error.

## CI (GitHub Actions)

```yaml
- run: pip install envparity
- run: envparity .env.ci --strict
```

## pre-commit (local hook)

```yaml
repos:
  - repo: local
    hooks:
      - id: envparity
        name: envparity
        entry: envparity
        language: system
        pass_filenames: false
```

## Scope and limitations

Parses common dotenv syntax: `KEY=value`, `export KEY=value`, quotes,
inline comments. It does not support multiline values or `${VAR}`
interpolation, and it checks key presence, not value correctness.

## Development

```bash
python -m unittest discover -s tests -t .
```

## License

MIT
