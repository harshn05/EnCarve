"""Initialize native operating-system certificate trust for builder HTTPS requests.

This module is called only by the builder entry point, before importing modules
that perform network operations. TLS certificate and hostname verification stay
enabled; truststore changes the certificate source, not verification policy.
"""

from __future__ import annotations

from ._vendor import truststore

_initialized = False


def initialize_tls() -> None:
    """Use the Windows system certificate store for subsequent SSL connections."""
    global _initialized
    if _initialized:
        return
    truststore.inject_into_ssl()
    _initialized = True
