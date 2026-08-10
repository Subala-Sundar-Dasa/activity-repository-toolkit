# Activity Repository Toolkit

[![CI](https://github.com/Subala-Sundar-Dasa/activity-repository-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/Subala-Sundar-Dasa/activity-repository-toolkit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Activity Repository Toolkit (`artk`) is a small, dependency-free Python tool for auditing and checkpointing normalized, evidence-oriented repositories of experiential activities. It helps researchers and educators preserve stable identifiers, provenance, relationships, controlled vocabularies, coverage requirements, and recoverable releases without locking their data into a proprietary platform.

The workflow behind the toolkit has been exercised on a private real-world repository containing 245 canonical activity records and more than 2,000 linked source, context, facilitation, evaluation, variation, and mapping records. Private records and source corpora are intentionally **not** included here.

## Why this exists

Large research collections often fail quietly: identifiers are reused, foreign keys drift, required fields disappear, unverified leads become accepted facts, or ZIP exports outlive the files they reference. `artk` makes those failures visible and creates checkpoints whose contents can be independently verified.

## Features

- required path and CSV-table checks;
- exact required-field validation;
- stable primary-key pattern and uniqueness checks;
- controlled-vocabulary validation;
- cross-table foreign-key validation;
- configurable coverage rules;
- machine-readable JSON audit reports;
- ZIP checkpoints with embedded file sizes and SHA-256 hashes;
- full checkpoint member, checksum, and CRC verification;
- synthetic example repository and automated tests;
- standard-library-only runtime.

## Quick start

```bash
python -m pip install -e .
artk audit examples/minimal-repository
artk checkpoint examples/minimal-repository --output example-checkpoint.zip
artk verify example-checkpoint.zip
```

Without installation:

```bash
PYTHONPATH=src python -m activity_repository_toolkit.cli audit examples/minimal-repository
```

## Repository contract

Place an `activity-repository.json` file at the root of the repository to declare required paths, tables, keys, relationships, coverage rules, and checkpoint contents. See [the configuration guide](docs/configuration.md) and the [minimal synthetic example](examples/minimal-repository/activity-repository.json).

The toolkit deliberately separates mechanics from content. It does not decide whether a source is credible, whether an activity is safe, or whether an interpretation is philosophically sound. It checks whether your declared repository contract is structurally satisfied and whether release bytes persist intact.

## Project status

Version 0.1.0 is an initial public-ready release candidate. The current priority is feedback on configuration clarity, portability, and additional deterministic checks that generalize across research repositories.

## Contributing

Bug reports, documentation improvements, configuration examples, and focused validation features are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Privacy and licensing

Do not place confidential records, copyrighted corpora, credentials, or participant data in a public example or issue. The included example is synthetic. Code is available under the [MIT License](LICENSE).

