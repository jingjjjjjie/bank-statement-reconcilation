"""Shared recommended limits for extraction requests; service limits still apply."""

from reconciliation.model.client import MAX_IMAGES, MAX_PROMPT


def warning(prompt, images):
    """Describe requests beyond the recommended bounds without truncating evidence."""
    if len(images) > MAX_IMAGES or len(prompt) > MAX_PROMPT:
        return (
            f"Oversized request: {len(images):,} images and {len(prompt):,} characters "
            f"(recommended limits: {MAX_IMAGES:,} images and {MAX_PROMPT:,} characters). "
            "Token usage, processing time and failure risk may increase."
        )
    return ""


def allowed(prompt, images, config=None):
    """Apply the latest run settings, defaulting older configurations to bounded requests."""
    return not warning(prompt, images) or bool((config or {}).get("allow_oversized_requests", False))
