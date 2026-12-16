# Implementation plan

1. Preserve the prototype baseline; fix draw semantics and add explicit result handling.
2. Add a monotonic chess clock, session serialization, SQLite data directory, and tests.
3. Add an engine worker with session/position guards and a legal fallback.
4. Replace the single-screen loop with a resizable dashboard, setup, and game screens while retaining the board assets.
5. Add training, analysis, profiles, settings, and packaging in dependency order. Verify each implemented behavior and record incomplete scope in `KNOWN_LIMITATIONS.md`.

The full product brief exceeds the prototype's current scope. Status is tracked in `REQUIREMENTS_TRACEABILITY.md`; a listed requirement is not considered delivered until implemented and tested.
