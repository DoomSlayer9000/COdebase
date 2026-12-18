
class   Cache():
    hostname = ""
    server   = ""
    aviable = True
    def __init__(self, hostname="127.0.0.1", port="11211"):
        
        try:
            import pylibmc
            self.hostname = "%s:%s" % (hostname, port)
            self.server = pylibmc.Client([self.hostname])
            if(not self.server):
                aviable = False
        except:
            aviable = True
 
    def set(self, key, value):
        """
        This method is used to set a new value
        in the memcache server.
        """
        try:
            self.server.set(str(key), value)
        except:
            return False
 
    def get(self, key):
        """
        This method is used to retrieve a value
        from the memcache server
        """
        try:
            return self.server.get(str(key))
        except Exception,e:
            return None
 
    def flush(self):
        
        try:
            self.server.flush_all()
            return True
        except:
            return False
 
if __name__ == '__main__':
    cache = Cache()
    cache.set("name", "reinier")
    retrieved = cache.get("name")
    print retrieved