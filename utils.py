import shutil 
import signal

class Uninterruptible:
    def __enter__(self):
        self.original_sigint_handler = signal.getsignal(signal.SIGINT)
        self.original_sigterm_handler = signal.getsignal(signal.SIGTERM)
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        signal.signal(signal.SIGINT, self.original_sigint_handler)
        signal.signal(signal.SIGTERM, self.original_sigterm_handler)
        
        
class DeleteIfNotSuccess:
    def __init__(self, path):
        self.path = path
        
    def __enter__(self):
        self.success = False
        return self
    
    def __exit__(self, exc_type, exc_value, traceback):
        if not self.success == True:
            print('something went wrong, deleting {}'.format(self.path))
            shutil.rmtree(self.path)
            
from functools import wraps
def cache(function):
    import hashlib, pickle, cloudpickle
    memo = {}
    def get_key(*args, **kwargs):
        try:
            hash = hashlib.md5(pickle.dumps([args, kwargs])).hexdigest()
        except (TypeError, AttributeError):
            hash = hashlib.md5(cloudpickle.dumps([args, kwargs])).hexdigest()
        return hash
    @wraps(function)
    def wrapper(*args, **kwargs):
        key = get_key(*args, **kwargs)
        if key in memo:
            return memo[key]
        else:
            rv = function(*args, **kwargs)
            memo[key] = rv
            return rv
    return wrapper
