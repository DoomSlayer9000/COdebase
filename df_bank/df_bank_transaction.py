# -*- coding: utf-8 -*-

from osv import osv
from osv import fields
from tools.translate import _
from datetime import datetime
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_TYPES
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_NATURE
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_bank_transaction(osv.osv):
    """
        name = "account.bank.statement.line"
        inherit = "account.bank.statement.line"
        description = "Bank Statement Line"
        This class allows you to define the Bank Statement Line.
        observation: type char,
        name: type char,
        date: type date,
        statement_date: type date,
        statement_id: type many2one,
        account_id: type many2one,
        document_id: type many2one,
        returns_id: type integer,
        returns_doc: type boolean,
        document_category_id: type many2one,
        nature: type selection,
        amount: type float,
        code: type char,
        type: type selection,
        lot: type char,
        client_or_supplier: type char,
        states: type selection,
    """

    _name = "account.bank.statement.line"
    _inherit = "account.bank.statement.line"
    _description = "Bank Statement Line"

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """ This Function that runs before loading the model view.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param obj_id: object id,
            @param view_id: view id,
            @param view_type: view type,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary that contains the view.
            This method is responsible for checking the modules
            that are azap installed and from which pericion makes
            the creation of the transaction and depending on the module
            patecion which the categories are done that show and allow
            select."""
        if context is None:
            context = {}
        res = super(df_bank_transaction, self).fields_view_get(cr, user,
                                          view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)
        if view_type == 'form':
            category_pool = self.pool.get('df.finance.document.category')
            domain = []
            categ_ids = category_pool.search(cr, user,
                     ['|', ('type_id.type', 'in', DOCUMENT_GROUP['bank']),
                            '&', ('type_id.type', 'in', ['transfer']),
                                ('nature', '=', 'credit')], context=context)
            if categ_ids:
                domain.append(('id', 'in', categ_ids))
                res['fields']['document_category_id']['domain'] = domain
            help_ref = _("By default is the acronym for the category of ")\
            + _("document supporting the transaction,can be modified by the")\
            + _("user.")
            res['fields']['ref']['help'] = help_ref
        return res

    def _function_document_select(self, cr, uid, ids, document_id, args,
                                  context=None):
        """ This method selects and returns all ids of the selected documents.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param document_id: document id,
            @param args: arguments,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary that contains the search."""
        model = self.pool.get(context['active_model'])
        objs = model.browse(cr, uid, context['active_id'], context=context)
        if not ids:
            return {}
        result = {}
        for line in objs.line_ids:
            line_list = line.search([('document_id', '!=', document_id.id)],
                                    limit=1)
            result[line.id] = line_list
        return result

    _columns = {
        'observation':
            fields.text('Observation',
                       help=_('By default takes the observation that supports')
                            + _('document, can be modified by the user.')),
        'name':
            fields.char('Number of transaction', size=64, required=False,
                         help=_("Sequential number generated automatically")),
        'date':
            fields.date('Date of issue', required=False,
                        help=_("Date of the transaction value.")),
        'statement_date': fields.date('Date Statement',
                                    help=_("Date of issuance of the statement")
                                        + _("that owns the transaction.")),
        'statement_id': fields.many2one('account.bank.statement', 'Statement',
                                        select=True, required=False,
                                        ondelete='cascade', readonly=True),
         'account_id': fields.many2one('account.account', 'Account',
                                       required=False),
        'document_id':
             fields.many2one('df.finance.document', 'Document',
#                              required=True,
                              help=_("Document supporting the transaction.")),
        'returns_id':
            fields.integer('Returns'),
        'returns_doc':
            fields.boolean('Returns', readonly=False),
        'document_category_id':
             fields.many2one('df.finance.document.category',
                             'Document category', required=True, store=False,
                             help=_("Classification of document supporting")
                                + _("the transaction.")),
        'nature':
                    fields.selection(DOCUMENT_NATURE, 'Nature',
                                     required=True, readonly=True,
                                help=_("Transaction nature associated with")
                                          + _("the category of the document")
                                          + _("(debit or credit).")),
        'amount':
            fields.float('Amount', readonly=False,
                     help=_("Amount of the transaction document supporting.")),
        'equivalent_amount':
            fields.float('Equivalent Amount', readonly=False,
         help=_("Equivalent Amount of the transaction document supporting.")),
        'code':
                    fields.char('Number of document', size=64,
                                help=_("Number of document")),
        'type':
            fields.selection(DOCUMENT_TYPES, 'Type',
                                     required=False,
                                     readonly=True,
                                     help=_("Document type associated with "
                                         "the category of the document.")),
        'lot':
            fields.char('Lot', size=64, help=_("Lot of the document")),
        'client_or_supplier':
            fields.char('Type', size=64, required=False, store=False),
        'states':
            fields.selection([('draft', 'Draft'),
                   ('processed', 'Processed'),
                   ('returned', 'Returned')], 'State', required=True,
                              readonly=True),
        }

    _defaults = {
        'name': '',
        'states': 'draft',
        'date':   lambda self, cr, uid,
                        context: context['date_ec'] if
                         context and 'date_ec' in
                         context else
                         datetime.strftime(datetime.today(), '%Y-%m-%d'),

        'returns_doc': False,
        'type': '',
    }

    def create(self, cr, uid, vals, context=None):
        """ This Function save the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            If the transaction that is the return area is Czech nature of
            the document
            is created and associated with Contrari nature, but is
            usually created."""
        code = self.pool.get('ir.sequence').get(cr, uid,
                                                 'transaction.sequence')
        docum_pool = self.pool.get('df.finance.document')
        doc_obj = docum_pool.browse(cr, uid, vals['document_id'],
                                    context=context)
        statement_date = context.get('date_sca', False)
        if 'returns_id' in vals:
            if doc_obj.nature == 'credit':
                na = 'debit'
                vals.update({'name': code,
                             'document_id': doc_obj.id,
                             'nature': na,
                             'partner_id': doc_obj.partner_id.id,
                             'ref': doc_obj.acronym,
                             'code': doc_obj.code,
                             'lot': doc_obj.lot,
                             'observation': doc_obj.description,
                             'type': doc_obj.type,
                             'statement_date': statement_date})
            else:
                na = 'credit'
                vals.update({'name': code,
                             'document_id': doc_obj.id,
                             'nature': na,
                             'partner_id': doc_obj.partner_id.id,
                             'ref': doc_obj.acronym,
                             'code': doc_obj.code,
                             'lot': doc_obj.lot,
                             'observation': doc_obj.description,
                             'type': doc_obj.type,
                             'statement_date': statement_date})
        else:
            vals.update({'name': code,
                         'document_id': doc_obj.id,
                         'nature': doc_obj.nature,
                         'partner_id': doc_obj.partner_id.id,
                         'ref': doc_obj.acronym,
                         'code': doc_obj.code,
                         'lot': doc_obj.lot,
                         'observation': doc_obj.description,
                         'amount': doc_obj.amount,
                         'equivalent_amount': doc_obj.equivalent_amount,
                         'type': doc_obj.type,
                         'statement_date': statement_date})
            if doc_obj.type in DOCUMENT_GROUP['bank']:
                docum_pool.write(cr, uid, doc_obj.id,
                         {'emission_date': statement_date}, context=context)
        return super(df_bank_transaction, self).create(cr, uid, vals,
                                                        context=context)

    #Cuando se devuelve un documento se crea una transaccion con el mismo
#    documento de referencia pero con naturaleza contraria.
    def function_returns(self, cr, uid, ids, context=None):
        """ function returns.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            If the transaction that is the return area is Czech nature of
            the document
            is created and associated with Contrari nature, but is
            usually created."""
        objs = self.browse(cr, uid, ids, context=context)[0]
        if objs.nature == 'debit':
            na = 'credit'
        else:
            na = 'debit'
        data = {
                    'document_category_id': objs.document_category_id.id,
                    'nature': na,
                    'ref': objs.ref,
                    'code': objs.code,
                    'amount': objs.amount,
                    'equivalent_amount': objs.equivalent_amount,
                    'document_id': objs.document_id.id,
                    'type': objs.type,
                    'lot': objs.lot,
                    'observation': objs.observation,
                    'returns_doc': False,
                    'states': objs.state,
                    'statement_id': objs.statement_id.id,
                    'journal_id': objs.journal_id.id,
                    'returns_id': objs.id
                }
        if objs.states == "processed":
            if isinstance(objs.id, (int, long)):
                ids_ = [objs.id]
            self.unlink(cr, uid, ids_, context)
        else:
            self.write(cr, uid, ids, {'returns_doc': True}, context=context)
        return self.create(cr, uid, data, context)

    def onchange_document_category(self, cr, uid, ids, document_category_id,
                                    context=None):
        """ onchange document category.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param document_category_id: document category id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary that contains the value.
            When the category is selected must fill some fields trasaccion."""
        values = {}
        if document_category_id:
            document_category = self.pool.get('df.finance.document.category')
            objs = document_category.browse(cr, uid, [document_category_id],
                                             context=context)
            if context is None:
                context = {}

            for obj in objs:
                if obj.type not in DOCUMENT_GROUP['bank'] and \
                        obj.type not in ['transfer']:
                    values['document_category_id'] = None
                if obj.type in ['transfer'] and obj.nature != 'credit':
                    values['document_category_id'] = None
                if obj.nature:
                    if obj.nature == 'credit':
                        context['supplier'] = True
                    else:
                        context['customer'] = True
                    values_aux = {'nature': obj.nature,
                              'type': obj.type_id.type,
                              'document_id': '',
                              'ref': obj.acronym}
                    values.update(values_aux)
        return {'value': values}

    def onchange_document(self, cr, uid, ids, document_id, context=None):
        """ onchange document.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param document_id: document id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary that contains the value.
            When you select a document the transaction fields are filled."""
        if document_id:
            document = self.pool.get('df.finance.document')
            objs_doc = document.browse(cr, uid, [document_id], context=context)
            for ob in objs_doc:
                if ob.type_id:
                    return {'value': {'document_category_id': ob.type_id.id,
                                       'observation': ob.description,
                                       'lot': ob.lot,
                                       'partner_id': ob.partner_id.id,
                                       'amount': ob.amount,
                                       'equivalent_amount':ob.equivalent_amount,
                                       'code': ob.code}
                            }
        return {}

    def onchange_returns(self, cr, uid, ids, returns_doc, document_category_id,
                          context=None):
        """ onchange returns.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param returns_doc: returns doc,
            @param document_category_id: document category id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary that contains the value.
            If the document is returned to the natulaza changes."""
        nature = ''
        if document_category_id:
            document_category = self.pool.get('df.finance.document.category')
            objs = document_category.browse(cr, uid, [document_category_id],
                                             context=context)
            for obj in objs:
                if obj.nature:
                    if returns_doc == True:
                        if obj.nature == 'credit':
                            return {'value': {'nature': 'debit'}}
                        else:
                            return {'value': {'nature': 'credit'}}
                    nature = obj.nature
        return {'value': {'nature': nature}}

    def change_to_draft(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'states': 'draft'})
        return True

    def change_to_processed(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'states': 'processed'})
        return True

    def change_to_returned(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'states': 'returned'})
        return True

    def unlink(self, cr, uid, ids, context=None):
        """ unlink.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            It redefines deleted because if the transaction\
             corresponds to a document in the document also\
              charge is removed."""
        if isinstance(ids, (int, long)):
            ids = [ids]
        for trans_id in ids:
            if not isinstance(trans_id, list):
                trans_id = [trans_id]
            self.delete_transaccion(cr, uid, trans_id, context)
            transaction_obj = self.browse(cr, uid, trans_id[0],
                                              context=context)
            if transaction_obj.document_id.type == 'surcharge':
                result = super(df_bank_transaction, self).unlink(cr, uid,
                                                             trans_id, context)
                pool_document = self.pool.get('df.finance.document')
                pool_document.unlink(cr, uid, transaction_obj.document_id.id,
                                      context=context)
            else:
                result = super(df_bank_transaction, self).unlink(cr, uid,
                                                             trans_id, context)
            return result

    def delete_transaccion(self, cr, uid, trans_ids, context=None):
        """ delete transaccion.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param trans_ids: transaccion id,
            @param context: context arguments, like lang, time zone
            delete a transaction."""
        pool_document = self.pool.get('df.finance.document')
        pool_statement = self.pool.get('account.bank.statement')
        if 'memory' not in context:
            for trans_id in trans_ids:
                transaction_obj = self.browse(cr, uid, trans_id,
                                              context=context)
                doc_obj = transaction_obj.document_id
                trans_ret_id = self.search(cr, uid, [('returns_id', '=',
                                                   trans_id)])
                if trans_ret_id:
                    self.unlink(cr, uid, trans_ret_id[0], context)
                    pool_statement.change_state_document_transaction(cr,
                                      uid, transaction_obj.document_id.id,
                                      transaction_obj.statement_date,
                                      transaction_obj.observation, context)
                else:
                    if transaction_obj.returns_id:
                        self.write(cr, uid, transaction_obj.returns_id,
                                   {'returns_doc': False}, context)
                    if doc_obj.state == 'bank_statement_r':
                        pool_document.for_call(cr, uid, [doc_obj.id],
                                   'processed', transaction_obj.statement_date,
                                    transaction_obj.observation, context)
                    else:
                        if doc_obj.type == 'surcharge':
                            for aux in doc_obj.child_ids:
                                pool_document.write(cr, uid, aux.id,
                                                {'percent_surcharge': 0,
                                                 'amount_surcharge': False},
                                                context)
                        pool_statement.change_state_document_transaction(cr,
                                      uid, transaction_obj.document_id.id,
                                      transaction_obj.statement_date,
                                      transaction_obj.observation, context)
        else:
            transaction_obj = self.browse(cr, uid, trans_ids[0],
                                          context=context)
            doc_obj = transaction_obj.document_id
            if len(trans_ids) == 2:
                pool_statement.change_state_document_transaction(cr,
                                  uid, transaction_obj.document_id.id,
                                  transaction_obj.statement_date,
                                  transaction_obj.observation, context)
            else:
                if doc_obj.state == 'bank_statement_r':
                    pool_document.for_call(cr, uid, [doc_obj.id],
                               'processed', transaction_obj.statement_date,
                                transaction_obj.observation, context)
                else:
                    if doc_obj.type == 'surcharge':
                        for aux in doc_obj.child_ids:
                            pool_document.write(cr, uid, aux.id,
                                                {'percent_surcharge': 0,
                                                 'amount_surcharge': False},
                                                context)
                    pool_statement.change_state_document_transaction(cr,
                                  uid, transaction_obj.document_id.id,
                                  transaction_obj.statement_date,
                                  transaction_obj.observation, context)

    def change_state_document(self, cr, uid, ids, document_id, context=None):
        """ change state document.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param document_id: document id,
            @param context: context arguments, like lang, time zone
            change state document.
            This function is redefined to not return anything.
            This function is the one who creates journal\
            entries for accounting"""
        pool_document = self.pool.get('df.finance.document')
        document_obj = pool_document.browse(cr, uid, document_id,
                                            context=context)
        context.update({'type': document_obj.type,
                                                'nature': document_obj.nature})
        if document_obj.nature == 'credit':
            if document_obj.type == 'cash_deposit':
                pool_document_cash = self.pool.get('df.cash.document')
                pool_document_cash.doc_deposit()
            elif document_obj.type == 'check':
                if document_obj.state != 'deposited':
                    pool_document.document_deposited()
            elif document_obj.type in ['transfer', 'liquidity_letter']:
                if document_obj.state != 'confirmed':
                    document_obj.document_confirmed()
            elif document_obj.type in ['change_letter', 'be_payment']:
                pool_document_effect = self.pool.get('df.treasury.effect')
                if document_obj.state != 'confirmed':
                    pool_document_effect.effect_confirmed()
        elif document_obj.nature == 'debit':
            if document_obj.type in ['transfer', 'check', 'onat_model',
                                     'liquidity_letter']:
                if document_obj.state != 'transit':
                    document_obj.document_transit()
            elif document_obj.type in ['change_letter', 'be_payment']:
                pool_document_effect = self.pool.get('df.treasury.effect')
                if document_obj.state != 'confirmed':
                    pool_document_effect.effect_confirmed()
            elif document_obj.type == 'credit_letter':
                pool_document_credit_letter = self.pool.\
                                               get('df.treasury.credit.letter')
                if document_obj.state != 'pending':
                    pool_document_credit_letter.credit_letter_pending()
        return {}


df_bank_transaction()
