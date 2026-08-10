# Contributing

Thank you for helping improve Activity Repository Toolkit.

## Before opening a change

1. Search existing issues and discussions.
2. Keep the proposal focused on reusable repository integrity or release tooling.
3. Do not include confidential records, participant data, copyrighted corpora, credentials, or private source material.
4. Use synthetic fixtures in tests.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
artk audit examples/minimal-repository
```

Pull requests should explain the failure mode being addressed, include tests, and preserve backward compatibility or document the migration clearly.

By contributing, you agree that your contribution is licensed under the MIT License used by this repository.

