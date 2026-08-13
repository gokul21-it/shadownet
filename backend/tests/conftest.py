# conftest.py -- ensure explanation_service is importable for mocking
import app.services.explanation_service  # noqa: F401 -- registers the module in sys.modules

