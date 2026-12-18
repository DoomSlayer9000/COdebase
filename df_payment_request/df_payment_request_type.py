#-*- coding:utf-8 -*-
'''
Created on 13/12/2012

@author: DESOFT
'''

from osv import fields, osv
from tools.translate import _
from osv import orm
from string import lower


class df_payment_request_type(osv.osv):

    _name = 'df.payment.request.type'
    _rec_name = 'description'

    def default_get(self, cr, uid, fields, context=None):
        """
        This function gets default values
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: List of fields for default value
        @param context: A standard dictionary for contextual values
        @return : default values of fields.
        """
        is_debit = context.get('is_debit', ' ')
        res = super(df_payment_request_type, self).default_get(cr,
                                        uid, fields, context=context)
        if is_debit != ' ':
            if is_debit == True:
                res['nature'] = 'debit'
            else:
                res['nature'] = 'credit'
        return res

    _columns = {
                'company_id':
                    fields.many2one('res.company', 'Company',
                                    required=True, invisible=True),
                'description':
                    fields.char('Description', size=64, required=True,
                    help="Descriptive name of the type of request."),
                'short_description':
                    fields.char('Short description', size=32, required=True,
                    help="Short description of the type of request."),
                'currency_id':
                    fields.many2one('res.currency', 'Currency', required=True,
                    help="Type of currency associated with the "
                    "type of request."),
                'nature':
                    fields.selection([
                                      ('debit', _("Debit")),
                                      ('credit', _("Credit")),
                                      ], 'Nature', select=True, required=True,
                                     help="Document's Nature."
                                        " Credit or debit."),
                }

    def _auto_init(self, cr, context=None):
        super(df_payment_request_type, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'df_payment_request_type_description_model_uid_unique_index'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "df_payment_request_type_description_model_uid_unique_index" ON df_payment_request_type (lower(description),company_id)')

    _defaults = {
       'company_id': lambda s, cr, uid, c: s.pool.get('res.company').\
                     _company_default_get(cr, uid, 'df.payment.request.type',
                                                                  context=c),
        'nature': "debit",
        }

    def _check_description(self, cr, uid, ids):
        """Verify that not exist more than one payment request type with
         the same description."""

        description = self.browse(cr, uid, ids[0]).description
        obj_ids = self.search(cr, uid, [('id', '!=', ids[0]),('company_id', '!=', self.browse(cr, uid, ids[0]).company_id.id)])
        for obj_id in obj_ids:
            if lower(self.browse(cr, uid, obj_id).description) == \
                lower(description):
                    return False
        return True

    def _check_short_description(self, cr, uid, ids):
        """Verify that not exist more than one payment request type with
         the same short description."""

        s_description = self.browse(cr, uid, ids[0]).short_description
        obj_ids = self.search(cr, uid, [('id', '!=', ids[0])])
        for obj_id in obj_ids:
            if lower(self.browse(cr, uid, obj_id).short_description) == \
                lower(s_description):
                    return False
        return True

    _constraints = [(_check_description,
                     "Error: The description must be unique by request type.",
                      ['description']),
                    (_check_short_description,
                     "Error: The short description must be unique "
                     "by request type.",
                      ['short_description']),
                    ]

df_payment_request_type()
