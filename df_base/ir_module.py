# -*-coding:utf-8-*-
""" Created on May 10, 2014
Refactorization of df_module.df_module

@autor: peterjunior
"""
from openerp.osv import osv


class ir_module(osv.osv):
    _inherit = 'ir.module.module'

    def update_translations(self, cr, uid, ids, filter_lang=None, context=None):
        context = context or {'overwrite': True}
        ids.sort()
        super(ir_module, self).update_translations(cr, uid, ids, filter_lang, context)

ir_module() 
