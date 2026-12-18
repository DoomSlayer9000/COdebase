# -*- coding: utf-8 -*-
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_concept(osv.osv):
    """
    This class is used in models that accounted for an operation
    is defined here and the ledger account.
    description: type char,
    company_id: type many2one,
    indicator_id: type many2one,
    property_account_id: type property,
    _check_description: The Description already exists,
    """
    _name = 'df.concept'
    _description = 'Concept'
    _rec_name = 'description'

    _columns = {
         'description':
            fields.char('Description', size=64, required=True),
         'company_id':
            fields.many2one('res.company', 'Company', required=True),
         'indicator_id':
            fields.many2one('df.indicator', 'Default Indicator',
                        domain="[('type', '=', 'normal')]"),
         'property_account_id':
            fields.property('df.concept', type='many2one',
                relation='account.account', string='Account',
                method=True, view_load=True, required=True),
    }

    def default_get(self, cr, uid, fields, context=None):
        """
        This function default_get: Function that make by default
        indicator field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: model fields,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains default fields.
        """
        if context is None:
            context = {}
        indicator_id = context.get('indicator_id', None)
        res = super(df_concept, self).default_get(cr, uid, fields,
                                                  context=context)
        if indicator_id != None:
            res['indicator_id'] = indicator_id
        return res

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: Function that filter
        indicator and account fields .
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param view_id: view id,
        @param view_type: view type,
        @param context: context arguments, like lang, time zone,
        @param toolbar: toolbar,
        @param submenu: submenu,
        @return: Returns a dictionary that contains the filter apply about
        the fields.
        """
        if context is None:
            context = {}
        res = super(df_concept, self).fields_view_get(cr, user, view_id,
                                                      view_type, context,
                                                      toolbar=toolbar,
                                                      submenu=submenu)
        if view_type == 'form':
            user_obj = self.pool.get('res.users').browse(cr, user, user,
                                                             context=context)
            domain = [('company_currency_id', '=',
                       str(user_obj.company_id.currency_id.id)),
                      ('currency_id', '=', False)]
            if 'type_id' in context and 'nature' in context:
                domain_ind = [('type', '=', 'normal')]
                if context.get('nature', False) == 'debit':
#                  Version 2.0 Indicadores
#                  domain.append(('nature', '=', 'outcome'))
                    domain_ind.append(('outcome', '=', True))
                elif context.get('nature', False) == 'credit':
#                  Version 2.0 Indicadores
#                  domain.append(('nature', '=', 'income'))
                    domain_ind.append(('income', '=', True))

                if context.get('type_id', False) in DOCUMENT_GROUP['bank']:
                    domain_ind.append(('bank', '=', True))
                if context.get('type_id', False) in DOCUMENT_GROUP['cash']:
                    domain_ind.append(('cash', '=', True))
                if context.get('type_id', False) in DOCUMENT_GROUP['treasury']:
                    domain_ind.append(('treasury', '=', True))

                res['fields']['indicator_id']['domain'] = domain_ind

                flag = False
                if context['type_id'] == DOCUMENT_GROUP['treasury'][0] and \
                                                context['nature'] == 'debit':
#                    list_ = ['101', '102', '103', '104', '105', '106', '107',
#                             '108']
                    type_ = 'liquidity'
                    flag = True
                elif context['type_id'] == DOCUMENT_GROUP['treasury'][4]:
#                        list_ = ['440', '441', '442', '443', '444', '445',
#                                  '446', '447', '448', '449']
                        type_ = 'payable'
                        flag = True
                elif context['type_id'] == DOCUMENT_GROUP['treasury'][1]:
                    if context['nature'] == 'debit':
#                        list_ = ['350']
                        type_ = 'other'
                        flag = True
                    elif context['nature'] == 'credit':
#                        list_ = ['575']
                        type_ = 'other'
                        flag = True
                elif context['type_id'] in DOCUMENT_GROUP['bank']:
                    if context['type_id'] == DOCUMENT_GROUP['bank'][2]:
                        if context['nature'] == 'debit':
#                            list_ = ['334', '335', '336', '337', '338', '339',
#                                     '340', '341', '342']
                            type_ = 'receivable'
                            flag = True
                        elif context['nature'] == 'credit':
#                            list_ = ['565', '566', '567', '568', '569']
                            type_ = 'payable'
                            flag = True
                    else:
                        if context['nature'] == 'debit':
#                            list_ = ['835', '836', '837', '838', '839', '840']
                            type_ = 'expense'
                            flag = True
                        elif context['nature'] == 'credit':
#                            list_ = ['920', '921', '922', '923', '924', '925']
                            type_ = 'income'
                            flag = True
                elif context['type_id'] == DOCUMENT_GROUP['cash'][0]:
#                    list_ = ['950', '951', '952']
                    type_ = 'income'
                    flag = True
                elif context['type_id'] in [DOCUMENT_GROUP['cash'][2],
                                            DOCUMENT_GROUP['cash'][3],
                                            DOCUMENT_GROUP['cash'][6]]:
#                    list_ = ['161', '162', '163']
                    type_ = 'receivable'
                    flag = True

                if flag:
                    account_ids = self.pool.get('account.account').search(cr,
                                                                          user,
                                                      [('type', '=', type_)],
                                                      context=context)
                    domain.append(('id', 'in', account_ids))
            res['fields']['property_account_id']['domain'] = domain
        return res

    def onchange_desc(self, cr, uid, ids, indicator_id, context=None):
        """
        This onchange onchange_desc: Onchange that make by default
        description field using the indicator name.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param indicator_id: indicator id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains default fields.
        """
        if indicator_id:
            description = self.pool.get('df.indicator').\
                            browse(cr, uid, indicator_id, context=context).name
            return {'value': {'description': description}}

    def _auto_init(self, cr, context=None):
        super(df_concept, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'df_concept_description_model_uid_unique_index'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "df_concept_description_model_uid_unique_index" ON df_concept (lower(description), company_id)')

    _defaults = {
        'company_id':
            lambda s, cr, uid,
                c: s.pool.get('res.company')._company_default_get(cr, uid,
                                                           'df.diet.concepts',
                                                                context=c),
    }

    _sql_constraints = [
        ('desc_unique', 'unique (description,company_id)',
            'The Description already exists!'),
    ]

    def _check_description(self, cr, uid, ids, context=None):
        """
        return true or false if already exists a diet
        concept with the given description
        """
        obj = self.browse(cr, uid, ids[0], context=context)

        return not self.search_count(cr, uid, [('description',
                                            'ilike', obj.description),
                                            ('id', '<>', obj.id)])

    _constraints = [
        (_check_description,
            'The Description already exists!', ['description', ]),
    ]

    def unlink(self, cr, uid, ids, context=None):
        """Controls the removal of an element of this model
        if it is associated with a line item."""
        if context is None:
            context = {}
        pool_cash_document_line = self.pool.get('df.finance.document.line')
        for id_ in ids:
            cash_document_line_ids = pool_cash_document_line.search(cr,
                                            uid, [('concept_id', '=', id_)],
                                            context=context)
            if len(cash_document_line_ids) != 0:
                raise osv.except_osv(_("Warning"),
                                 _("You can not delete this concept "
                                   "because it is associated with a detail "
                                   "line of a cash document"))
        return super(df_concept, self).\
                                        unlink(cr, uid, ids, context=context)

df_concept()
