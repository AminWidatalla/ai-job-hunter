from app.config import settings
from app.models import Application

class ApplicationSafetyError(Exception):
    pass

def submit_application(application: Application) -> None:
    # Deliberately fail closed. Implement only for a source that permits automation.
    if not settings.auto_apply_enabled:
        raise ApplicationSafetyError("Auto-apply is disabled. Enable it only after configuring and testing a permitted source adapter.")
    raise ApplicationSafetyError("No approved source-specific submission adapter is configured.")
