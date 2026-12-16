# Requirements traceability

Original D2/D3 identifiers are unavailable because their documents are absent. IDs below are **expanded brief IDs**, not replacements for course IDs.

| Requirement ID | Description | Module | Test ID | Status |
|---|---|---|---|---|
| EXP-01 | Standard legal chess | `src/game.py` | `test_chess_rules.py` | Implemented in prototype; being extended |
| EXP-02 | Fischer clock | `src/chess_clock.py` | `test_session.py` | Implemented, limited presets |
| EXP-03 | Local session persistence | `src/storage.py` | `test_session.py` | Implemented, basic UI |
| EXP-04 | Computer opponent | `src/engine.py` | `test_session.py` | Implemented, Stockfish unverified |
| EXP-05 | Dashboard and setup | `src/desktop.py` | Headless smoke | Partial |
| EXP-06 | Academy and puzzles | TBD | TBD | Deferred |
| EXP-07 | Analysis and position editor | TBD | TBD | Deferred |
| EXP-08 | Standalone Linux package | TBD | Smoke test | Deferred |
| NFR-02* | Rejected moves preserve state | `src/session.py` | 100-iteration reliability | Passed; D6 original procedure unavailable |

*The supplied brief describes this identifier. It has not been checked against an actual D6 file.
