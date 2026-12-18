# -*-coding:utf-8-*-
""" Created on May 10, 2014
Refactorization of df_translation.Envi dict for passing context in workflows
calls

@autor: peterjunior
"""

from openerp.workflow import wkf_expr
from openerp import pooler
from inspect import getargspec


WkfEnv = wkf_expr.Env


class ExtendedEnv(WkfEnv):
    """ The following is to pass the context to the browse method in workflows
    actions to allow the translation of messages in the scope of those actions
    """
    def __init__(self, cr, uid, model, ids):
        super(ExtendedEnv, self).__init__(cr, uid, model, ids)
        self.pool = pooler.get_pool(cr.dbname)
        self.context = {
            'lang': self.pool.get('res.users').context_get(cr, uid)['lang'],
            }

    def __getitem__(self, key):
        if (key in self.columns) or (key in dir(self.obj)):
            attr = getattr(self.obj, key, False)
            args = [self.cr, self.uid, self.ids[0]]
            if hasattr(attr, '__call__') and 'context' in getargspec(attr)[0]:
                args.append(self.context)
            res = self.obj.browse(*args)
            return res[key]
        else:
            return super(ExtendedEnv, self).__getitem__(key)

wkf_expr.Env = ExtendedEnv
