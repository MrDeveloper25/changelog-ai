class LLMConfig:
    def __init__(self, *args, **kwargs):
        self.provider = "mock"
        self.model = "mock"


class LLMCache:
    def __init__(self, config=None):
        self.config = config
        self.store = {}

    def get(self, key, default=None):
        return self.store.get(key, default)
    
    def set(self, key, value):
        self.store[key] = value


class MockAdapter:
    def complete(self, prompt: str, **kwargs):
        return """
# Changelog

## Added
- Mock feature generated from commits

## Fixed
- Mock fixes applied

## Changed
- System improvements
"""


def get_adapter(config=None):
    return MockAdapter()