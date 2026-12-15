# Security and trust

The browser loads the runtime and Python modules from the static site. Its worker parses JSON and runs the same analysis entry point as the CLI. Imported files provide data only. Keep a trusted copy of the build and use a local HTTP server or HTTPS. The model digest binds claims to declared inputs. It does not authenticate declarations, sign evidence, or attest to any running target.

The shared JSON entry point limits encoded input to 64 KiB, rejects duplicate fields, invalid UTF-8, unpaired surrogates and nonfinite numbers. The CLI reads at most one byte beyond the size limit and reports malformed inputs as UNKNOWN. Catalogs use a separate 4 MB input limit. Generated evidence is checked before returning a definitive verdict. Worker termination cancels a browser run. The verified model is intentionally bounded and excludes arbitrary code execution.

A certificate establishes only its encoded invariant under model assumptions. Validate extracted facts against pinned source and check local declarations before treating a verdict as actionable. Report a suspected checker or adapter defect with a small model, certificate or witness, Concord revision, command and expected result. Remove private paths and proprietary inputs before discussing an issue publicly.
