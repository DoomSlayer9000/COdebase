# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _


class df_currency(osv.osv):
    _name = 'res.currency'
    _description = 'Currency'
    _inherit = 'res.currency'

    _columns = {
        'currency_coins_dtls_ids':
            fields.one2many('df.cash', 'currency_id',
                        string="Coins's Denominations",
                        domain=[('cash_type', '=', 'coins')],
                        context={'cash_type': 'coins'}, required=True,
                        help='This is the denomination of the coins of '
                                                            'the currency'),
        'currency_bills_dtls_ids':
            fields.one2many('df.cash', 'currency_id',
                        string="Bills's Denominations",
                        domain=[('cash_type', '=', 'bills')],
                        context={'cash_type': 'bills'},
                        required=True,
                        help='This is the denomination of the bills of '
                                                            'the currency'),
     }

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_cash_fund = self.pool.get('df.cash.fund')
        for id_ in ids:
            cash_fund_ids = pool_cash_fund.search(cr,
                                            uid, [('currency_id', '=', id_)],
                                            context=context)
            if len(cash_fund_ids) != 0:
                raise osv.except_osv(_("Warning"),
                                 _("You can not delete this currency "
                                   "because it is associated with "
                                   "a cash fund"))
        return super(df_currency, self).\
                                        unlink(cr, uid, ids, context=context)

df_currency()


class df_cash(osv.osv):
    _name = 'df.cash'
    _description = 'Cash '

    _columns = {
        'currency_id':
            fields.many2one('res.currency', 'Currency', required=True),
        'cash_type':
            fields.selection([('bills', 'Bills'),
                            ('coins', 'Coins')],
                               'Cash type', required=True),
        'denomination':
            fields.float('Denomination'),
    }

    def _default_cash_type(self, cr, uid, context=None):
        """Finds type of cash type according to object.
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: A standard dictionary for contextual values
        """
        cash_type = context and context.get('cash_type', '') or 'bills'
        return cash_type

    _defaults = {
        'cash_type': _default_cash_type,
    }

    _sql_constraints = [
        ('den_currency_cash ', 'unique (currency_id, cash_type, denomination, company_id)',
            'Already exists that description and currency!!!'),
        ('chk_denomination', 'CHECK (denomination > 0)',
            'The denomination is invalid!'),
    ]

    def _check_cash_type(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        #si es moneda o billetes pero tiene valores enteros
        #entonces no puede tener parte fraccionaria
        if obj.denomination and int(obj.denomination) > 0 and \
                        (obj.denomination - int(obj.denomination)) > 0:
            return False
        #si es un billete no puede tener parte fraccionaria
        if obj.cash_type == 'bills' and\
                        (obj.denomination - int(obj.denomination)) > 0:
            return False
        if obj.denomination == 0.00 or obj.denomination == 0:
            return False
        return True

    _constraints = [
        (_check_cash_type, 'The Denomination is invalid',
            ['cash_type', 'denomination']),
    ]

df_cash()


#class df_concept(osv.osv):
#    _name = 'df.concept'
#    _description = 'Concept'
#    _rec_name = 'description'
#
#    _columns = {
#        'company_id':
#            fields.many2one('res.company', 'Company', required=True),
#        'description':
#            fields.char('Description', size=64, required=True),
#        'indicator_id':
#            fields.many2one('df.indicator', 'Default Indicator',
#                        domain="[('type', '=', 'normal')]"),
#    }
#
#    def onchange_desc(self, cr, uid, ids, indicator_id, context=None):
#        if indicator_id:
#            description = self.pool.get('df.indicator').\
#                          browse(cr, uid, indicator_id, context=context).name
#            return {'value': {'description': description}}
#
#    _defaults = {
#        'company_id':
#            lambda s, cr, uid,
#                c: s.pool.get('res.company')._company_default_get(cr, uid,
#                                                           'df.diet.concepts',
#                                                                context=c),
#    }
#
#    _sql_constraints = [
#        ('desc_unique', 'unique (description)',
#            'Already exists that description !!'),
#    ]
#
#    def _check_description(self, cr, uid, ids, context=None):
#        """
#        return true or false if already exists a diet
#        concept with the given description
#        """
#        obj = self.browse(cr, uid, ids[0], context=context)
#
#        return not self.search_count(cr, uid, [('description',
#                                            'ilike', obj.description),
#                                            ('id', '<>', obj.id)])
#
#    _constraints = [
#        (_check_description,
#           'The Diet Concept Description already exists!', ['description', ]),
#    ]
#
#    def unlink(self, cr, uid, ids, context=None):
#        if context is None:
#            context = {}
#        pool_cash_document_line = self.pool.get('df.finance.document.line')
#        for id in ids:
#            cash_document_line_ids = pool_cash_document_line.search(cr,
#                                            uid, [('concept_id', '=', id)],
#                                            context=context)
#            if len(cash_document_line_ids) != 0:
#                raise osv.except_osv(_("Warning"),
#                                 _("You can not delete this concept "
#                                   "because it is associated with a detail "
#                                   "line of a cash document"))
#        return super(df_concept, self).\
#                                        unlink(cr, uid, ids, context=context)
#
#df_concept()


class df_indicator_inherit(osv.osv):
    _name = 'df.indicator'
    _inherit = 'df.indicator'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_concept = self.pool.get('df.concept')
        for id_ in ids:
            concept_ids = pool_concept.search(cr,
                                            uid, [('indicator_id', '=', id_)],
                                            context=context)
            if len(concept_ids) != 0:
                raise osv.except_osv(_("Warning"),
                                 _("You can not delete this indicator "
                                   "because it is associated with a concept"))
        return super(df_indicator_inherit, self).\
                                        unlink(cr, uid, ids, context=context)

df_indicator_inherit()
