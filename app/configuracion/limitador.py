"""Rate limiting por IP con slowapi"""

from slowapi import Limiter
from slowapi.util import get_remote_address

limitador = Limiter(key_func=get_remote_address)
