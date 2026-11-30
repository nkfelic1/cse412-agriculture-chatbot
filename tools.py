import re
from connectDB import get_connection, load_config

# list of banned words related to modifying or deleting database items, used in ensure_request_allowed
_BANNED_WORDS = ['drop', 'delete', 'update', 'insert', 'alter', 'create', 'truncate', 'remove', 
                 'modify', 'create', 'replace', 'grant', 'revoke', 'commit', 'rollback', 'savepoint',
                 'lock', 'unlock', 'merge', 'call', 'execute', 'prepare', 'deallocate',
                 'set', 'declare', 'open', 'fetch', 'close', 'begin', 'add', 'replace', 'overwrite',
                 'erase', 'wipe', 'purge', 'destroy', 'kill', 'shutdown', 'rename',
                 ]

_BANNED_RE = re.compile(r"\b(?:" + "|".join(_BANNED_WORDS) + r")(?:s|d|ed|es|ing)?\b", re.IGNORECASE)

#  tool to check if request is allowed based on if it doesn't contain the banned keywords
def ensure_request_allowed(request: str) -> bool:
    """
    Return True if the request is allowed (does not contain banned words), False otherwise.
    """
    if not request or not request.strip():
        return False
    return _BANNED_RE.search(request) is None
