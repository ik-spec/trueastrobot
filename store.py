# unified store adapter (safe for onboarding/settings)

try:
    from app.services.settings_store import store as _store  # preferred
except Exception:
    _store = None

if _store is None:
    # fallback: no-op store to avoid crashes
    class _Dummy:
        def update(self, **kwargs):
            return None
    _store = _Dummy()

# Public API:
#  - from app.store import store
#  - import app.store as store; store.update(...)
store = _store

def update(**kwargs):
    try:
        return store.update(**kwargs)
    except Exception:
        return None
