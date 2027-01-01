[app]

# Human-readable name of the application shown in the launcher.
title = Chess Game

# Package identifier (used for the apk filename and Android package id).
package.name = chessgame
package.domain = org.pucit.chessgame

# Where the Python sources live (this directory).
source.dir = .

# File extensions to include when packaging.
source.include_exts = py,png,jpg,kv,atlas,ttf

# Entry point.
source.main = main.py

# Application version.
version = 1.0

# Python runtime + libraries. Pinned versions are avoided here because
# python-for-android ships a Kivy recipe that picks a known-good Kivy
# release for whatever p4a version we build with; pinning to a different
# version forces p4a to fall back to pip, which has no Android wheels.
# The `chess` package is pure-Python so pip installs it on the device
# with no native toolchain.
requirements = python3,kivy,chess

# Orientation locked to portrait (chess board is square, portrait is best on phones).
orientation = portrait

# No network / sensor permissions required.
android.permissions =

# Android API targets. API 31 is the current stable target used by
# python-for-android; min API 21 (Lollipop) covers > 99% of devices.
android.api = 31
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a

# Pin the Android build-tools version. Buildozer 1.6.0 otherwise tries to
# fetch build-tools;38.0.0rc2 (an unreleased RC) and the build fails with
# "Aidl not found". 34.0.0 is a stable version that ships with aidl and
# is compatible with android.api = 31.
android.build_tools_version = 34.0.0

# Accept the Android SDK licence automatically. Required for headless CI
# builds (GitHub Actions) and harmless on local builds.
android.accept_sdk_license = True

# Pin the python-for-android checkout that Buildozer clones before every
# build. Without this, Buildozer ignores any pip-installed p4a version and
# clones master from GitHub, which currently targets Python 3.14 for the
# device and crashes during the project-install stage on a broken pip
# (cannot import capture_logging from pip._internal.utils.logging). The
# v2023.9.16 tag still builds Python 3.11 for the device, where the pip
# chain works.
p4a.branch = v2023.09.16

# Disable logcat spam filter so build errors are visible.
android.logcat_filters = *:S python:D

# Fullscreen off — we want the status bar visible.
fullscreen = 0

# Presplash / icon (fall back to Kivy defaults if the user does not
# provide these; both are optional).
# icon.filename = %(source.dir)s/assets/icon.png
# presplash.filename = %(source.dir)s/assets/presplash.png

[buildozer]

# Logging verbosity: 0 = error, 1 = info, 2 = debug.
log_level = 2

# Refuse to run as root; Buildozer is happier as a normal user.
warn_on_root = 1
