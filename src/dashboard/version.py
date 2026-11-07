"""Shared package and dashboard release version."""

# Python uses development release notation; the UI labels these builds as demos.
__version__ = "0.1.0.dev2"
DISPLAY_VERSION = "v" + __version__.replace(".dev", "-demo.")
