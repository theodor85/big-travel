"""Back-compat: toast lives in message_toast."""

from __future__ import annotations

from big_travel.render.message_toast import MessageToast, SaveToast

__all__ = ["MessageToast", "SaveToast"]
