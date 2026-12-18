# -*- coding: utf-8 -*-
import wraptools

__all__ = ['wraptools']

global __builtins_super__
__builtins_super__ = __builtins__['super']


class _super_(__builtins_super__):
    def __getattribute__(self, name):
        try:
            return __builtins_super__(_super_, self).__getattribute__(name)
        except AttributeError:
            return self.__getattr__(name)

__builtins__['super'] = _super_
