# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Self-repair loop: when the generated ASP program fails, Savanty classifies the failure (four-way taxonomy), uses the solver's minimal unsatisfiable core to guide a repair, and retries. Solving has a timeout.
- Model access through OpenAI-compatible endpoints: Ollama Cloud by default, falling back to OpenAI.
- Web frontend (Vue) and a desktop app (Slint).
- ASP benchmark with 77 labelled instances across seven problem domains, plus an evaluation harness with baselines.
- Tests for the failure taxonomy, minimal cores and the repair loop; CI with ruff and pytest.
- Documentation site.

### Changed
- Packaging and dependency management moved from Poetry to uv.

### Removed
- The single-page HTML template bundled in the package; the new web frontend replaces it.

## [0.2.1] - 2025-08-22

### Changed
- Refreshed locked dependencies.

## [0.2.0] - 2025-08-22

### Added
- Describe an optimization problem in plain English; Savanty translates it into Answer Set Programming with DSPy and solves it with Clingo.
- Command-line interface.
- MCP server (FastMCP) so the solver can be used from MCP clients.

[Unreleased]: https://github.com/Skelf-Research/savanty/compare/0.2.1...HEAD
[0.2.1]: https://github.com/Skelf-Research/savanty/compare/0.2.0...0.2.1
[0.2.0]: https://github.com/Skelf-Research/savanty/releases/tag/0.2.0
