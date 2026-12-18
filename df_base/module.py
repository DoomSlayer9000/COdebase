# -*- coding: utf-8 -*-
""" Created on May 10, 2014
Refactorization of df_module

@author: peterjunior
"""

from openerp import modules
#from osv import osv
import logging

_logger = logging.getLogger(__name__)

get_modules_old = modules.module.get_modules

def get_modules():
    ''' Returns the list of module names
    
    Replace get_modules function from openerp.modules.module.py in order to
    load modules according to dependency graph. This allow to load translations
    on the suitable order
     
    Created on Sep 5, 2013

    @author: Roberto
    '''
    plist = get_modules_old()
    res = []
    mdls = {}
    for mdl in plist:
        inf = modules.module.load_information_from_description_file(mdl)
        if inf:
            if inf['depends']:
                mdls[mdl] = inf
            else:
                res.append(mdl)
    plist = mdls.keys()
    while plist:
        mdl = plist.pop(0)
        inf = mdls[mdl]
        inf['depends'] = filter(lambda m: m not in res, inf['depends'])
        if inf['depends']:
            unmet_depends = filter(lambda m: m not in plist, inf['depends'])
            if unmet_depends:
                _logger.error('module %s: Unmet dependencies: %s', mdl, ','.join(unmet_depends))
            else:
                plist.append(mdl)
        else:
            res.append(mdl)
    return res

setattr(modules, 'get_modules', get_modules)
setattr(modules.module, 'get_modules', get_modules)

