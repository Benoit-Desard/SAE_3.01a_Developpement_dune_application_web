import pytest
from app import app

@pytest.fixture
def testapp():
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
    )
    return app

@pytest.fixture
def client(testapp):
    return testapp.test_client()

@pytest.fixture
def runner(testapp):
    return testapp.test_cli_runner()