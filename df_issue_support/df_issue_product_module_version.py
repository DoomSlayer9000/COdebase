# -*- coding: utf-8 -*-
'''
Created on 06/06/2012

@author: Desoft SSP
'''

from osv import osv
from osv import fields
import time
from datetime import datetime
from tools.translate import _



class df_issue_product_module_version(osv.osv):
    """ Class that relates the product whit supplier, modules and version. 
    """

    _name = 'df.issue.product.module.version'
#    _name = 'product.product'
    _description = 'Issue Product Module Version'
#    _inherits = {'product.product': 'product_module_version'}
#    _inherit = 'product.product'
     
    
    _columns = {
        'product_id':fields.many2one('product.product', 'Product'),
        'supplier_id':fields.many2one('res.partner', 'Supplier', domain=[('supplier', '=', 'True')]),        
        'module_ids':fields.one2many('df.issue.product.module', 'module_id'),
        'version_ids':fields.one2many('df.issue.product.version', 'version_id'),
#        'module_ids': fields.many2many('df.issue.product.module',
#                                   'df_issue_product_module_rel',
#                                           'module_id', 'product_id','Module'),
#        'version_ids': fields.many2many('df.issue.product.version',
#                                   'df_issue_product_version_rel',
#                                           'version_id', 'product_id','Version'),        
       
        
    }   

    _auto = True

df_issue_product_module_version()

class df_issue_product_module(osv.osv):
    """ Class that contains the product's modules. 
    """

    _name = 'df.issue.product.module'
    _description = _('Issue Product Module')    
    
    _columns = {
        'name': fields.char('Module', size = 128, required = True),
        'module_id':fields.many2one('df.issue.product.module.version', 'Module'),
        'description': fields.text('Description'),
    }  

    _auto = True


df_issue_product_module()


class df_issue_product_version(osv.osv):
    """ Class that contains the product's versions. 
    """

    _name = 'df.issue.product.version'
    _description = _('Issue Product Version')
        
    
    _columns = {
        'name': fields.char('Version', size = 128, required = True),
        'version_id':fields.many2one('df.issue.product.module.version', 'Version'),        
    }  

    _auto = True


df_issue_product_version()



