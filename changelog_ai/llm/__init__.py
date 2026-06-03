class LLMConfig:
    def __init__(self, *args, **kwargs):
        self.provider = "mock"
        self.model = "mock"


class LLMCache:
    def __init__(self):
        pass


def get_adapter(*args, **kwargs):
    raise NotImplementedError("LLM adapter not implemented yet")