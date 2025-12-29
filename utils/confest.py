import shutil
import os
import pytest

def clear_pycache():
    for root, dirs, files in os.walk("."):
        for d in dirs:
            if d == "__pycache__":
                shutil.rmtree(os.path.join(root, d))
    if os.path.exists(".pytest_cache"):
        shutil.rmtree(".pytest_cache")

@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    clear_pycache()
