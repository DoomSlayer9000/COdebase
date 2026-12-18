# -*- coding: utf-8 -*-

from openerp.osv.orm import BaseModel

def __getattr__(self, name):
    """
    Proxies attribute accesses to the `inherits` parent so we can call methods defined on the inherited parent
    (though inherits doesn't use Python inheritance).
    Handles translating between local ids and remote ids.
    Known issue: doesn't work correctly when using python's own super(), don't involve inherit-based inheritance
                 when you have inherits.
    """
    for model, field in self._inherits.iteritems():
        proxy = self.pool.get(model)
        if hasattr(proxy, name):
            attribute = getattr(proxy, name)
            if not hasattr(attribute, '__call__'):
                return attribute
            break
    else:
        raise AttributeError, "'%s' object has no attribute '%s'" % (type(self).__name__, name)

    def _proxy(cr, uid, ids, *args, **kwargs):
        objects = self.browse(cr, uid, ids, kwargs.get('context', None))
        lst = [obj[field].id for obj in objects if obj[field]]
        return getattr(proxy, name)(cr, uid, lst, *args, **kwargs)

    return _proxy

setattr(BaseModel, '__getattr__', __getattr__)
