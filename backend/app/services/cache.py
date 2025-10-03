class QueryCache:
    def __init__(self, ttl=300):
        self.ttl = ttl
        self.store = {}  # key -> (result, expiry)

    def get(self, key):
        v = self.store.get(key)
        if not v: return None
        result, expiry = v
        if time.time() > expiry:
            del self.store[key]
            return None
        return result

    def set(self, key, value):
        self.store[key] = (value, time.time() + self.ttl)

    def invalidate(self):
        self.store.clear()