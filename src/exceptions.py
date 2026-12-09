class ClientConnectError(Exception):
    pass

class DatabaseError(Exception):
    pass

class EncodeError(Exception):
    pass

class ClientAncorError(Exception):

    def __init__(self, message, status_code:int|None=None):
        super().__init__(message)
        self.status_code = status_code

class AgentError(Exception):
    pass

class ReRankingError(Exception):
    pass

class CacheError(Exception):
    pass