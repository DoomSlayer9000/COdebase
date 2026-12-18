#-*- coding:utf-8 -*-
'''
Created on 13/12/2012

@author: DESOFT
'''

from osv import fields, osv
from tools.amount_to_text import *
from tools.translate import _
from osv import orm


class df_payment_request_type_sequence(osv.osv):
    """This class allow generate sequences for a payment request or order."""

    _name = 'df.finance.talonary'
    _inherit = 'df.finance.talonary'

    _columns = {
            'payment_request_type_id':
                fields.many2one('df.payment.request.type', 'request Type'),
                }

    def _check_uniq_payment_request_type(self, cr, uid, ids):
        """Verify that exist only one active sequence for
         payment request type."""

        actual_record = self.browse(cr, uid, ids[0])
        list_id = self.search(cr, uid, [('id', '!=', ids[0])])
        for record in self.browse(cr, uid, list_id):
            active = record.active
            pay_ord_type = record.payment_request_type_id
            if active == actual_record.active == True:
                if pay_ord_type == actual_record.payment_request_type_id:
                    return False
        return True

    _constraints = [
                    (_check_uniq_payment_request_type,
                    "The request type must be unique per active "
                    "sequence!",
                    ['active', 'payment_request_type_id']),
                     ]

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """Configure the views depending of the module."""

        if 'module' in context:
            view_ids = -1
            if context.get('module') == 'payment_request':
                if view_type == 'search':
                    view_ids = self.pool.get('ir.ui.view').\
                                    search(cr, user, [('name', '=',
                              'df.payment.request.sequence.search')], limit=1,
                                            context=context)
            elif context.get('module') == 'treasury':
                if view_type == 'search':
                    view_ids = self.pool.get('ir.ui.view').\
                                search(cr, user, [('name', '=',
                                  'df.talonary.search')], limit=1,
                                            context=context)
            elif context.get('module') == 'cash':
                if view_type == 'search':
                    view_ids = self.pool.get('ir.ui.view').\
                                    search(cr, user, [('name', '=',
                                  'df.talonary.search')], limit=1,
                                            context=context)
            if view_ids != -1:
                return super(df_payment_request_type_sequence, self).\
                                                fields_view_get(cr, user,
                                                        view_ids[0],
                                                        view_type,
                                                        context=context,
                                                        toolbar=toolbar,
                                                        submenu=submenu)
        return super(df_payment_request_type_sequence, self).\
                                    fields_view_get(cr, user,
                                            view_id, view_type,
                                            context=context, toolbar=toolbar,
                                                            submenu=submenu)

df_payment_request_type_sequence()
