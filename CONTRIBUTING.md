# Contributing

Thanks for your interest in the project. This file collects the things
you'll want to know before sending a patch.

## Local development

The repository holds both the desktop build (Pygame, under `src/`) and
the mobile build (Kivy, under `mobile/`). Both share the same
`python-chess` rule engine.

Set up a virtual environment once:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Run the desktop app:

```bash
.venv/bin/python -m src.main
```

Run the mobile app on desktop for UI iteration:

```bash
.venv/bin/python -m pip install kivy
.venv/bin/python mobile/main.py
```

Run the tests:

```bash
.venv/bin/python -m pytest -q
```

## Coding conventions

- Python 3.10+; stick to the standard library and the dependencies
  already listed in `requirements.txt` unless there is a strong reason.
- Four-space indents, no tabs. `.editorconfig` encodes this.
- Keep rule changes in `ChessGame` (both builds); the UI layers must
  stay a thin view over that controller.
- Commit messages follow Conventional Commits:
  `feat(mobile): …`, `fix(ci): …`, `docs: …`, `chore: …`,
  `test(mobile): …`.

## Releases (APK)

The Android APK is built and published automatically whenever a tag
matching `v*` is pushed. The workflow is at
`.github/workflows/android.yml`.

To cut a new release:

```bash
# Make sure main is clean and pushed.
git checkout main
git pull

# Annotated tag; the body goes into the release description.
git tag -a v1.2.0 -m "short release note"
git push origin v1.2.0
```

Watch the build at `https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/actions`.
When it finishes, the APK is attached to the release at
`https://github.com/ahmad-pervaiz/Chess-Game-SE-Project/releases/tag/v1.2.0`.

## Pull requests

- One logical change per PR. Split refactors and behaviour changes into
  separate commits when you can.
- Include a short **Test Plan** in the PR body — the template
  prompts for it.
- Don't bump the version in `buildozer.spec` or `CHANGELOG.md` yourself;
  that's done at release-tag time.
