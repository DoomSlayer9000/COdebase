#-*- coding:utf-8 -*-
'''
Created on 10/04/2013

@author: DESOFT
'''

from osv import fields, osv
from threading import Semaphore
from osv import orm
#from lxml import etree
from tools.translate import _
from datetime import datetime
from openerp.addons.df_finance.df_finance_document import (
    df_finance_document, DOCUMENT_WITH_TERMS
    )
from genericpath import exists
from lxml import etree
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP

sync_lines_mutex = Semaphore()

PAYMENT_DOCUMENTS = ['check',
                     'transfer',
                     'onat_model',
                     'liquidity_letter'
                     ]


class df_finance_document_inherited(osv.osv):
    """Extend the financial document to create financial documents
    from a payment or recovery order lines."""

    _name = 'df.finance.document'
    _inherit = 'df.finance.document'

    def _get_nature(self, cr, uid, context=None):
        """Return True if the nature of the document is debit otherwise
        return False."""

        if context == None:
            context = {}
        if 'nature' in context:
            return context.get('nature') == 'debit'
        return False

    def _get_doc_type(self, cr, uid, context=None):
        """Return True if the document is a pure financial document otherwise
        return False."""

        if context == None:
            context = {}
        if 'type' in context:
            return context.get('type') in ['check',
                    'transfer', 'change_letter', 'be_payment', 'onat_model',
                        'liquidity_letter', 'credit_letter']
        return False

    def set_amount_to_pay_ord_line(self, cr, uid, ids, line, context=None):
        """Actualize the amount attribute of the payment order line passed by
        parameters with the value of the amount attribute of the correspondent
        financial document line for the paid or recovered order line."""

        if context is None:
            context = {}
        pool_fd_line = self.pool.get('df.finance.document.line')
        fd_line_ids = pool_fd_line.search(cr, uid,
                [('pay_ord_line_id', '=', line.id)], context=context)
        fd_line = pool_fd_line.browse(cr, uid,
                                      fd_line_ids[len(fd_line_ids) - 1],
                                         context=context)
        if line.amount == line.solicited_amount:
            line.write({'amount': fd_line.amount}, context=context)
        else:
            line.write({'amount': line.amount + fd_line.amount},
                                                     context=context)

    def set_amount_to_a_cancelled_ord_line(self, cr, uid, ids, line,
                                                         context=None):
        """Actualize the amount attribute of the payment order line passed by
        parameters with the value of the amount attribute of the correspondent
        financial document line for the cancelled order line."""

        if context is None:
            context = {}
        pool_fd_line = self.pool.get('df.finance.document.line')
        fd_line_ids = pool_fd_line.search(cr, uid,
                [('pay_ord_line_id', '=', line.id)], context=context)
        fd_line = pool_fd_line.browse(cr, uid,
                                      fd_line_ids[len(fd_line_ids) - 1],
                                         context=context)
        if line.amount != line.solicited_amount:
            line.write({'amount': line.amount - fd_line.amount},
                                                     context=context)

    def _change_important_states(self, cr, uid, ids, field_name,
                                                        arg, context={}):
        """Is execute when change the state of all types of financial documents
        In dependence of the type of the financial document it realize
        different actions with the order lines related with the document."""

        result = {}
        for doc in self.browse(cr, uid, ids, context=context):
            result[doc.id] = True
            #if nature is debit
            if doc.nature == 'debit':
                    if doc.type in ['credit_letter', 'be_payment',
                                               'change_letter']:
                        if doc.type == 'credit_letter':
                            pool_cl = self.pool. \
                                get('df.treasury.credit.letter')
                            cl_id = pool_cl. \
                                search(cr, uid, [('document_id', '=', ids[0])])
                            cl_list = pool_cl.browse(cr, uid, cl_id)
                            if cl_list:
                                if not cl_list[0].parent_credit_letter_id:
                                    break
                        elif doc.type == 'be_payment' or \
                                doc.type == 'change_letter':
                            pool_effect = self.pool.get('df.treasury.effect')
                            effect_id = pool_effect. \
                                search(cr, uid, [('document_id', '=', ids[0])])
                            effect_list = pool_effect. \
                                    browse(cr, uid, effect_id)
                            if effect_list:
                                if effect_list[0].payment_term:
                                    break
                        #if the state of the document is returned.
                        if doc.state == 'returned':
                            #It cancelled all the lines of the payment order
                            #related with the financial document.
                            for line in doc.pay_ord_line_ids:
                                line.payment_order_line_cancel(context=context)
                        #if the state of the document is processed, transit or
                        #pending.
                        elif doc.state in ['processed', 'transit', 'pending']:
                            #It get from the historical of states the before
                            #state of the document.
                            if doc.state == 'processed':
                                for line in doc.pay_ord_line_ids:
                                    line. \
                                    payment_order_line_paid(context=context)
                            idss = self.pool.get('df.finance.state.historic').\
                                search(cr, uid,
                                       [('finance_document_id', '=', doc.id)])
                            before_state = self.pool. \
                                    get('df.finance.state.historic').\
                                browse(cr, uid, idss[len(idss) - 1], context).\
                                    state_key
                            #If the before state was returned.
                            if before_state == 'returned':
                                #It paid all the order details lines related
                                #with the financial document.
                                for line in doc.pay_ord_line_ids:
                                    line. \
                                    payment_order_line_paid(context=context)
                            #If the before state was processed or in bank.
                            elif before_state == 'processed':
                                #For each detail line related with
                                #the document.
                                for line in doc.pay_ord_line_ids:
                                    #It get the payment order of the line.
                                    obj = self.pool.get('df.payment.order'). \
                                            browse(cr, uid, line.\
                                                payment_order_id.id, context)
                                    #if the payment order state is different of
                                    #approved.
                                    if obj.state != 'approved':
                                        #It approved the payment order.
                                        obj.\
                                        payment_order_approved(context=context)
                                    #It approved all the payment order lines
                                    #related with the financial document.
                                    line.write({'state': 'approved'})
                        elif doc.state == 'bank_statement':
                            #For each line related with the financial document.
                            for line in doc.pay_ord_line_ids:
                                #It get the payment order of the line.
                                obj = self.pool.get('df.payment.order'). \
                                    browse(cr, uid, line.payment_order_id.id,
                                            context)
                                #if the state of the payment order is different
                                #of approved.
                                if obj.state != 'approved':
                                    #The payment order is approved.
                                    obj.payment_order_approved(context=context)
                                #approved all the details lines related with
                                #the document.
                                line.write({'state': 'approved'})
                    elif doc.type in ['check', 'transfer',
                                                 'onat_model',
                                                 'liquidity_letter']:
                            #if the state of the document is returned.
                        if doc.state == 'returned':
                            #cancelled all the details lines related with the
                            #document.
                            for line in doc.pay_ord_line_ids:
                                line.payment_order_line_cancel(context=context)
                        elif doc.state in ['processed', 'transit', 'pending']:
                            #Get from the historical of states the before state
                            #of the document.
                            if doc.state in ['transit']:
                                for line in doc.pay_ord_line_ids:
                                    line. \
                                    payment_order_line_paid(context=context)
                            elif doc.state == 'processed':
                                idss = self.pool. \
                                    get('df.finance.state.historic'). \
                                        search(cr, uid,
                                        [('finance_document_id', '=', doc.id)])
                                before_state = self.pool.\
                                    get('df.finance.state.historic').\
                                    browse(cr, uid, idss[len(idss) - 1],
                                           context).state_key
                                #If the before state was returned.
                                if before_state == 'returned':
                                    #Paid all the lines of the payment order
                                    #related with the document.
                                    for line in doc.pay_ord_line_ids:
                                        line.\
                                    payment_order_line_paid(context=context)
                        elif doc.state == 'bank_statement':
                            #For each line related with the document.
                            for line in doc.pay_ord_line_ids:
                                #Get the payment order of the line.
                                obj = self.pool.get('df.payment.order'). \
                                    browse(cr, uid, line.payment_order_id.id,
                                            context)
                                #if the state of the payment order is different
                                #of approved.
                                if obj.state != 'approved':
                                    #Approved the payment order.
                                    obj.payment_order_approved(context=context)
                                #Approved all the details lines of the payment
                                #order related with the document.
                                line.write({'state': 'approved'})
            else:
                    if doc.type == 'check':
                        pool_module = self.pool.get('ir.module.module')
                        module = 'df_cash'
                        module_ids = pool_module.search(cr, uid,
                                                        [('name', '=', module),
                                                         ('state', 'in',
                                                            ['installed'])])
                        if len(module_ids) and doc.state in ['pend_depos']:
                            for line in doc.pay_ord_line_ids:
                                doc.set_amount_to_pay_ord_line(line,
                                                               context=context)
                                line. \
                                payment_order_line_received(context=context)
                        elif doc.state in ['deposited']:
                            for line in doc.pay_ord_line_ids:
                                doc.set_amount_to_pay_ord_line(line,
                                                               context=context)
                                line. \
                                payment_order_line_received(context=context)
                        elif doc.state == 'processed':
                            idss = self.pool. \
                                get('df.finance.state.historic'). \
                                    search(cr, uid,
                                    [('finance_document_id', '=', doc.id)])
                            before_state = self.pool.\
                                get('df.finance.state.historic').\
                                browse(cr, uid, idss[len(idss) - 1],
                                       context).state_key
                            #if the before state was returned.
                            if before_state == 'returned':
                                #Paid all the details lines of the payment
                                #order related with the document.
                                for line in doc.pay_ord_line_ids:
                                    doc.set_amount_to_pay_ord_line(
                                                        line, context=context)
                                    line. \
                                payment_order_line_received(context=context)
                        elif doc.state == 'returned':
                            #Cancelled all the details lines of the payment
                            #order related with the document.
                            for line in doc.pay_ord_line_ids:
                                doc.set_amount_to_a_cancelled_ord_line(line,
                                                            context=context)
                                line.payment_order_line_cancel(context=context)
                    elif doc.type == 'transfer' or \
                        doc.type == 'liquidity_letter':
                        if doc.state == 'processed':
                            for line in doc.pay_ord_line_ids:
                                    doc.set_amount_to_pay_ord_line(
                                                        line, context=context)
                                    line. \
                                payment_order_line_received(context=context)
                        elif doc.state == 'returned':
                            #Cancelled all the details lines of the payment
                            #order related with the document.
                            for line in doc.pay_ord_line_ids:
                                doc.set_amount_to_a_cancelled_ord_line(line,
                                                            context=context)
                                line.payment_order_line_cancel(context=context)
                    elif doc.type in ['change_letter',
                                                 'be_payment']:
                        pool_effect = self.pool.get('df.treasury.effect')
                        effect_id = pool_effect. \
                            search(cr, uid, [('document_id', '=', ids[0])])
                        effect_list = pool_effect. \
                                browse(cr, uid, effect_id)
                        if effect_list:
                            if effect_list[0].payment_term:
                                break
                        if doc.state == 'processed':
                            for line in doc.pay_ord_line_ids:
                                    doc.set_amount_to_pay_ord_line(
                                                        line, context=context)
                                    line. \
                                payment_order_line_received(context=context)
                        elif doc.state == 'returned':
                            #Cancelled all the details lines of the payment
                            #order related with the document.
                            for line in doc.pay_ord_line_ids:
                                doc.set_amount_to_a_cancelled_ord_line(line,
                                                            context=context)
                                line.payment_order_line_cancel(context=context)
        return result

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        """If var po_pd_i in context then hide all documents buttons else
        call _hidden_button_form parent method."""

        if 'po_pd_i' in context:
            res = {}
            documents = self.browse(cr, uid, ids)
            for document in documents:
                states = {'hide_btn_reviewed': True,
                          'hide_btn_pend_depos': True,
                          'hide_btn_transit': True,
                          'hide_btn_processed': True,
                          'hide_btn_annulled': True,
                          'hide_btn_expired': True,
                          'hide_btn_cancelled': True,
                          'hide_btn_confirmed': True,
                          'hide_btn_pending': True,
                          'hide_btn_deposited': True,
                          'hide_btn_returned': True,
                          'hide_btn_pend_signature': True,
                      }
                res[document.id] = states
            return res
        else:
            return super(df_finance_document_inherited, self). \
                    _hidden_button_form(cr, uid, ids, field, arg, context)

    def _check_unique_indicator_id_analytic_id(self, cr, uid, lines,
                                               context=None):
        for line1 in lines:
            if line1.pay_ord_line_id and line1.pay_ord_line_id.id:
                return True
        return super(df_finance_document_inherited, self). \
            _check_unique_indicator_id_analytic_id(cr, uid, lines, context)

    def store_function(self, cr, uid, ids, context={}):
        """Return the ids of the financial documents."""

        return ids

    @staticmethod
    def _evalue_complete_data(res, data, context=None):
        """Verify if all data are complete: emission date, partner,
        company bank account, in the case of the nature of document is debit
        partner bank account too. Is use to show or hide the button that allow
        add payment order lines to the document."""

        if context is None:
            context = {}
        if 'value' not in res:
            res['value'] = {}
        if 'have_operation' in data:
            res['value']['have_operation'] = data['have_operation']
        if data['emmision_date'] and data['partner_id'] and \
           data['company_bank_account_id']:
            if 'nature' in context:
                if data['partner'] == True and context['nature'] == 'debit':
                    if data['partner_bank_account_id']:
                        res['value']['data_complete'] = True
                    else:
                        res['value']['data_complete'] = False
                else:
                    res['value']['data_complete'] = True
            else:
                res['value']['data_complete'] = False
        else:
            res['value']['data_complete'] = False
        return res

    def onchange_company(self, cr, uid, ids, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id,
                                            context=None):
        """Evaluate if all data are complete call method:
         _evalue_complete_data"""

        if context is None:
            context = {}
        res = super(df_finance_document_inherited, self). \
                onchange_company_data(cr, uid, ids, company_id,
                                       company_bank_account_id,
                                        context)
        data = {}
        data['emmision_date'] = emmision_date
        data['partner_id'] = partner_id
        if partner_id:
            data['partner'] = self.pool.get('res.partner'). \
                                        browse(cr, uid, partner_id).supplier
        else:
            data['partner'] = None
        data['company_bank_account_id'] = company_bank_account_id
        data['partner_bank_account_id'] = partner_bank_account_id
        return self._evalue_complete_data(res, data, context)

    def onchange_due(self, cr, uid, ids, emmision_date,
                        partner_id, company_bank_account_id,
                              partner_bank_account_id, context=None):
        """Evaluate if all data are complete call method:
         _evalue_complete_data"""

        if context is None:
            context = {}
        res = super(df_finance_document_inherited, self). \
                    onchange_due_date(cr, uid, ids, emmision_date, context)
        data = {}
        data['emmision_date'] = emmision_date
        data['partner_id'] = partner_id
        if partner_id:
            data['partner'] = self.pool.get('res.partner'). \
                                        browse(cr, uid, partner_id).supplier
        else:
            data['partner'] = None
        data['company_bank_account_id'] = company_bank_account_id
        data['partner_bank_account_id'] = partner_bank_account_id
        return self._evalue_complete_data(res, data, context)

    def _partner_and_bankaccount(self, cr, uid, res, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id,
                              context=None):
        """Evaluate if all data are complete call method:
         _evalue_complete_data. If document type is check and the partner
         selected is an employee or if document type is onat_model then
         an operation has to be defined for the document."""

        data = {}
        data['have_operation'] = False
        data['emmision_date'] = emmision_date
        data['partner_id'] = partner_id
        if partner_id:
            data['partner'] = self.pool.get('res.partner'). \
                                        browse(cr, uid, partner_id).supplier
        else:
            data['partner'] = None
        data['company_bank_account_id'] = company_bank_account_id
        data['partner_bank_account_id'] = partner_bank_account_id

        if 'type' in context and partner_id:
            if context.get('type') == "check" and \
            self.pool.get('res.partner'). \
                browse(cr, uid, partner_id, context).employee:
                    data['have_operation'] = True
            elif context.get('type') == "onat_model":
                data['have_operation'] = True
        return df_finance_document_inherited. \
                _evalue_complete_data(res, data, context)

    def onchange_partner(self, cr, uid, ids, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id,
                              context=None):
        """Call method: _partner_and_bankaccount."""

        if context is None:
            context = {}
        res = super(df_finance_document_inherited, self). \
                onchange_partner_data(cr, uid, ids, partner_id, company_id,
                                    partner_bank_account_id, context=context)
        return self._partner_and_bankaccount(cr, uid, res, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id, context)

    def onchange_partner_bank_account(self, cr, uid, ids, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id,
                              context=None):
        """Call method: _partner_and_bankaccount."""

        if context is None:
            context = {}
        res = super(df_finance_document_inherited, self). \
                onchange_partner_data(cr, uid, ids, partner_id, company_id,
                                            partner_bank_account_id, context)
        return self._partner_and_bankaccount(cr, uid, res, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id, context)

    _columns = {
            'pay_ord_line_ids':
                fields.many2many('df.payment.order.line',
                                'df_pay_ord_line_finc_line_rel', 'finc_doc_id',
                                'pay_ord_line_id', 'Payment order lines'),
            'is_debit':
                fields.boolean('Is debit', store=False),
            'is_correct_document':
                fields.boolean('Is_correct_document',
                                                            store=False),
            'change_imp_states':
                fields.function(_change_important_states, type='boolean',
                                store={
                                       'df.finance.document': (store_function,
                                     ['state'], 10),
                                },
                            invisible=True),
            'data_complete': fields.boolean('Data complete'),
            'hide_btn_reviewed':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_pend_depos':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_transit':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_processed':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_annulled':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_expired':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_cancelled':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_confirmed':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_pending':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_deposited':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_returned':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
            'hide_btn_pend_signature':
                fields.function(_hidden_button_form, type='boolean',
                  string='Hide button reviewed', multi="show_btn_form"),
        }

    _defaults = {
        'is_debit': _get_nature,
        'is_correct_document': _get_doc_type,
        'data_complete': False,
        }

    def _check_payment_order_details_line(self, cr, uid, ids, context=None):
        """Verify that the documents that hasn't term have at least one
        detail line."""

        if context is None:
            context = {}
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.type not in DOCUMENT_WITH_TERMS  \
                    and obj.type in PAYMENT_DOCUMENTS and obj.state == 'draft':
                return len(self.browse(cr, uid, ids[0]).pay_ord_line_ids) > 0
        return True

    def _check_date_emmission_reception(self, cr, uid, ids, context=None):
        """Verify that the detail lines reception date of the order
        related with the documents that hasn't term  has to be less or equal
        than the financial documents emission date."""

        if context is None:
            context = {}
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.type not in DOCUMENT_WITH_TERMS \
                        and obj.type in PAYMENT_DOCUMENTS:
                df_emmission_date = obj.emission_date
                for po_line_id in self.browse(cr, uid,
                                              ids[0]).pay_ord_line_ids:
                    po_reception_date = \
                            self.pool.get('df.payment.order.line').browse(cr,
                              uid, po_line_id.id).payment_order_reception_date
                    if po_reception_date > df_emmission_date:
                        return False
        return True

    def _check_supplier_po_fd(self, cr, uid, ids, context=None):
        """Verify that the detail lines partner of the order
        related with the documents that hasn't term has to be equal
        than the financial documents partner."""

        if context is None:
            context = {}
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.type not in DOCUMENT_WITH_TERMS \
                        and obj.type in PAYMENT_DOCUMENTS:
                df_partner = False
                if obj.partner_id:
                    df_partner = obj.partner_id.id
                for po_line_id in self.browse(cr, uid,
                                              ids[0]).pay_ord_line_ids:
                    po_supplier_id = self.pool.get('df.payment.order.line'). \
                        browse(cr, uid, po_line_id.id).payment_order_partner.id
                    if df_partner != po_supplier_id:
                        return False
        return True

    def _check_bank_account_po_fd(self, cr, uid, ids, context=None):
        """Verify that the detail lines company bank account of the order
        related with the documents that hasn't term  has to be equal
        than the financial documents company bank account."""

        if context is None:
            context = {}
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.type not in DOCUMENT_WITH_TERMS \
                        and obj.type in PAYMENT_DOCUMENTS:
                df_company_bank_account_id = obj.company_bank_account_id.id
                for po_line_id in self.browse(cr, uid,
                                              ids[0]).pay_ord_line_ids:
                    po_company_bank_account_id = self.pool.  \
                        get('df.payment.order.line'). \
                          browse(cr, uid, po_line_id.id). \
                                payment_order_bank_account.id
                    if df_company_bank_account_id != \
                                                    po_company_bank_account_id:
                        return False
        return True

    def _check_supplier_bank_account_po_fd(self, cr, uid, ids, context=None):
        """Verify that the detail lines partner bank account of the order
        related with the documents that hasn't term has to be equal
        than the financial documents partner bank account."""

        if context is None:
            context = {}
        if ids:
            obj = self.browse(cr, uid, ids[0])
            if obj.type not in DOCUMENT_WITH_TERMS \
                        and obj.type in PAYMENT_DOCUMENTS:
                df_partner_bank_account_id = obj.partner_bank_account_id.id
                for po_line_id in self.browse(cr, uid,
                                              ids[0]).pay_ord_line_ids:
                    po_supplier_bank_account_id = self.pool. \
                        get('df.payment.order.line'). \
                            browse(cr, uid, po_line_id.id). \
                                payment_order_partner_bank_account.id
                    if po_supplier_bank_account_id:
                        if df_partner_bank_account_id != \
                                    po_supplier_bank_account_id:
                            return False
        return True

    def _check_details_lines(self, cr, uid, ids, context=None):
        """This restriction not exist now. Always return True."""

        return True

    _constraints = [(_check_payment_order_details_line,
                  "Error: Have to exist at least one valid \
                    payment order detail line in the document.",
                    ['pay_ord_line_ids']),
                    (_check_date_emmission_reception,
                  "Error: All reception date´s payment order´s lines \
                    must be bigger than emmission date´s financial document.",
                    ['pay_ord_line_ids']),
                    (_check_supplier_po_fd,
                  "Error: All payment order´s suppliers \
                    must be equals than financial document´s partner.",
                    ['pay_ord_line_ids']),
                    (_check_bank_account_po_fd,
                  "Error: All payment order´s company bank accounts \
                    must be equals than financial document´s company \
                         bank account.",
                    ['pay_ord_line_ids']),
                    (_check_supplier_bank_account_po_fd,
                  "Error: All payment order´s supplier bank accounts \
                    must be equals than financial document´s partner \
                         bank accounts.",
                    ['pay_ord_line_ids']),
                    (_check_details_lines,
                    "Error! Must be at least one detail line item in the "
                        "financial document.",
                    ['line_ids']), ]

    def create(self, cr, uid, vals, context=None):
        """When the financial document of follows type: check, transfer,
        onat_model or liquidity_letter, is created; the details lines are
        synchronized."""

        if context is None:
            context = {}
        id_new = super(df_finance_document_inherited, self). \
                create(cr, uid, vals, context)
        if 'type' in context:
            if context.get('type') in ['check', 'transfer', 'onat_model',
                                       'liquidity_letter']:
                self.sync_pay_lines(cr, uid, id_new, context)
        return id_new

    def unlink(self, cr, uid, ids, context=None):
        """Delete all document in draft state and actualized the order lines
        related."""

        if context == None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        for idss in ids:
            obj = self.browse(cr, uid, idss, context)
            if obj.state in ['draft']:
                for po_line in obj.\
                    pay_ord_line_ids:
                    dummy = po_line.dummy
                    context['deleting'] = True
                    po_line.write({'dummy': not dummy}, context=context)
        return super(df_finance_document_inherited, self). \
                                    unlink(cr, uid, ids, context)

    def write(self, cr, uid, ids, vals, context=None):
        """When the financial document of follows type: check, transfer,
        onat_model or liquidity_letter, is written; the details lines are
        synchronized. Check mark used in paid the order details lines if the
        document belong to treasury area and the field advanced set False."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        result = super(df_finance_document_inherited, self). \
                write(cr, uid, ids, vals, context)
        if 'type' in context:
            if context.get('type') in ['check', 'transfer', 'onat_model',
                                       'liquidity_letter']:
                self.sync_pay_lines(cr, uid, ids, context)
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            var = ['cash', 'treasury', 'payroll', 'distribution']
            if obj.type in DOCUMENT_GROUP['treasury']:
                for line in obj.line_ids:
                    if line.pay_ord_line_id:
                        line.pay_ord_line_id.write({'used_in_paid': True},
                                               context=context)
                        if line.pay_ord_line_id.payment_order_id.\
                                                        provenance in var:
                            line.write({'advanced': False}, context=context)
        return result

    def fields_view_get(self, cr, uid, view_id=None, view_type=None,
                         context=None, toolbar=False, submenu=False):
        """Configure form views in correspondence with the nature of the
        financial document."""

        res = super(df_finance_document_inherited,
                    self).fields_view_get(cr, uid, view_id,
                                                view_type, context=context,
                                                    toolbar=toolbar,
                                                        submenu=submenu)
        if context is None:
            context = {}
        if 'nature' in context:
            doc = etree.XML(res['arch'])
            if view_type == 'form':
                doc = etree.XML(res['arch'])
                if context.get('nature') == 'debit':
                    exist_lines = doc.xpath("//page[@name='pay_ord_lines']")
                    if len(exist_lines) > 0:
                        node = exist_lines[0]
                        node.set('string', _("Payment order lines"))
                    node2 = doc.xpath("////field[@name='amount']")[0]
                    node2.set('string', _("Amount payable"))
                    if 'pay_ord_line_ids' in res['fields']:
                        res['fields']['pay_ord_line_ids']['string'] = \
                                                            _('Amount payable')
                else:
                    node = doc.xpath("//page[@name='pay_ord_lines']")[0]
                    node.set('string', _("Recovery order lines"))
                    node2 = doc.xpath("////field[@name='amount']")[0]
                    node2.set('string', _("Amount receiable"))
                    if 'pay_ord_line_ids' in res['fields']:
                        res['fields']['pay_ord_line_ids']['string'] = \
                                                        _('Amount receivable')
                res['arch'] = etree.tostring(doc)
        return res

    def show_reconciled_detail_line_wizard(self, cr, uid, ids,
                                            fin_doc_id, data, context=None):
        """Load the wizard which allow reconciled the detail line."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        wiz = self.pool. \
                get('df.payment.order.treasury.reconciled.order.line'). \
                        browse(cr, uid, ids[0], context=context)
        wiz_view = wiz.open_reconciled_payment_order_line(fin_doc_id, data,
                                                            context=context)
        return wiz_view

    def _get_lines_need_reconciled(self, cr, uid, ids, date, doc,
                                                             context=None):
        current_currency = doc.currency_id.id
        company_currency = doc.journal_id.company_id.currency_id.id
        context['Show_wizard'] = False
        lines = []
        if doc.first_move_date:
            rate_date = doc.first_move_date
        else:
            rate_date = date
        for line in doc.line_ids:
            line_data = {}
            if line.pay_ord_line_id.move_line1_id:
                if current_currency != company_currency:
                    if line.pay_ord_line_id.payment_request_line_id:
#                        line_amount = line.pay_ord_line_id. \
#                                        payment_request_line_id.amount
                        line_amount = line.amount
                        amount = self._convert_amount(cr, uid,
                                        current_currency, company_currency,
                                     line_amount, rate_date, context=context)
                        if amount > line.pay_ord_line_id. \
                                            payment_request_line_id.residual:
                            descount = amount - line.pay_ord_line_id. \
                                            payment_request_line_id.residual
                            context['Show_wizard'] = True
                            line_data['model'] = 'df.payment.request.line'
                            line_data['id'] = line.pay_ord_line_id. \
                                                payment_request_line_id.id
                            line_data['real_line_amount'] = line_amount
                            line_data['converted_line_amount'] = amount
                            line_data['descount'] = descount
                            lines.append(line_data)
                    else:
                        amount = self._convert_amount(cr, uid,
                                        current_currency, company_currency,
                                    line.amount, rate_date, context=context)
                        if amount > line.pay_ord_line_id.residual:
                            descount = amount - line.pay_ord_line_id.residual
                            context['Show_wizard'] = True
                            line_data['model'] = 'df.payment.order.line'
                            line_data['id'] = line.pay_ord_line_id.id
                            line_data['real_line_amount'] = line.amount
                            line_data['converted_line_amount'] = amount
                            line_data['descount'] = descount
                            lines.append(line_data)
                else:
                    break
            else:
                break
        return lines

    def for_call_rest(self, cr, uid, ids, state_to, date, observations,
                      context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]

        obj = self.browse(cr, uid, ids[0], context=context)
        state_from = obj.state
        lot = context['lot'] if 'lot' in context else ''
        state_hist_id = self._create_status_history(cr, uid, ids, state_to,
                                                date, observations, context)
        if state_to != 'pending':
            self.df_create_account_move(cr, uid, ids, obj, state_from,
                                        state_to, ids[0], date, state_hist_id,
                                        context=context)
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            flag = False
            actual_state = ' '
            if obj.state_historic_ids:
                for historic in obj.state_historic_ids:
                    if historic.move_id.id:
                        flag = True
                        actual_state = historic.state_key
                        break
            if flag and actual_state != ' ':
                state_hist_pool = self.pool.get('df.finance.state.historic')
                line_pool = self.pool.get('df.finance.document.line')
                mov_line_pool = self.pool.get('account.move.line')
                state_hist_id = []
                for aux in obj.state_historic_ids:
                    state_hist_id.extend(state_hist_pool.search(cr, uid,
                                         [('state_key', '=', actual_state),
                                          ('id', '=', aux.id)],
                                                            context=context))
                if len(state_hist_id):
                    state_hist_obj = state_hist_pool.browse(cr, uid,
                                                            state_hist_id[0],
                                                            context=context)
                    account_move_line_ids = []
                    for account_move_line_id in state_hist_obj.move_id.line_id:
                        account_move_line_ids.append(account_move_line_id.id)
                    line_ids = []
                    for obj_line in obj.line_ids:
                        line_ids.append(obj_line.id)
                    for line_obj in line_pool.browse(cr, uid, line_ids,
                                                     context=context):
                        move_lines = \
                        mov_line_pool.browse(cr, uid, account_move_line_ids,
                                              context=context)
                        if move_lines[0].currency_id or \
                            move_lines[1].currency_id:
                            account_mov_line_id = mov_line_pool.search(cr,
                                     uid,
                                   [
                                   ('amount_currency', '=',
                                                        line_obj.amount),
                                   ('id', 'in', account_move_line_ids),
                                   ('indicator_id', '=',
                                             line_obj.indicator_id.id),
                                   ('analytic_account_id', '=',
                                              line_obj.analytic_id.id),
                                   ], context=context)
                        else:
                            account_mov_line_id = mov_line_pool.search(cr,
                                            uid,
                                    ['|',
                                    ('debit', '=', line_obj.amount),
                                    ('credit', '=', line_obj.amount),
                                    ('id', 'in', account_move_line_ids),
                                    ('indicator_id', '=',
                                                line_obj.indicator_id.id),
                                    ('analytic_account_id', '=',
                                                line_obj.analytic_id.id),
                                           ], context=context)
                        if len(account_mov_line_id):
                            pay_ord_line_vals = {}
                            pay_ord_line_vals['move_line2_id'] = \
                                                    account_mov_line_id[0]
                            exist = False
                            if line_obj.pay_ord_line_id and \
                                        line_obj.pay_ord_line_id.move_line2_id:
                                exist = \
                                    line_obj.pay_ord_line_id.move_line2_id.id
                            list_state = ['cancelled', 'expired',
                                          'annulled']
                            flag_ = False
                            if exist:
                                if line_obj.pay_ord_line_id.state != 'paid':
                                    flag_ = True
                                elif actual_state in list_state:
                                    flag_ = True
                            if flag_ or not exist and line_obj.pay_ord_line_id:
                                line_obj.pay_ord_line_id.\
                                            write(pay_ord_line_vals,
                                                    context=context)
        #Modificando Aqui
        #Inicio
        if state_to == 'bank_statement_r':
            self.write(cr, uid, ids, {'state': state_to,
                                      'status_bar': 'bank_statement'},
                       context=context)
        else:
            self.write(cr, uid, ids, {'state': state_to,
                                      'status_bar': state_to,
                                      'lot': lot}, context=context)
        return True

    def for_call(self, cr, uid, ids, state_to, date, observations,
                 context=None):
        """This method write the id of the accounting movement related with
        each financial document line."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if self._check_period(cr, uid, [], date, context=context):
            if state_to != 'pending':
                for document in self.browse(cr, uid, ids, context):
#                    importe a calcular = 0
#                    for obj_line in document.line_ids:
                    lines = self._get_lines_need_reconciled(cr, uid, ids,
                                                        date, document,
                                                          context)
                    if len(lines) != 0 and context['Show_wizard']:
                        del context['Show_wizard']
                        data = {'date': date,
                                'state_to': state_to,
                                'observations': observations,
                                'lines': lines
                                }
#                        line_id = None
#                        if context.get('model') == 'df.payment.order.line':
#                            line_id = obj_line.pay_ord_line_id.id
#                        else:
#                            line_id = obj_line.pay_ord_line_id. \
#                                            payment_request_line_id.id
#                            importe a calcular += linea.importe - LDOP.importe residual
#                        return self. \
#                            show_reconciled_detail_line_wizard(cr, uid,
#                                        document.id, document.id, data,
#                                                                context)
                #Fin
        else:
            raise osv.except_osv(_("Error"), _("This period is close"))
        #Fin
        return self.for_call_rest(cr, uid, ids, state_to, date,
                                                observations, context)

    def _create_account_move(self, cr, uid, move_date, move_data,
                            move_lines_data, current_currency,
                            company_currency, partner_account_currency,
                            rate_date, context=None):
        if context is None:
            context = {}

        move_pool = self.pool.get('account.move')
        move_line_pool = self.pool.get('account.move.line')

        # Crea el asiento contable
        move_id = move_pool.create(cr, uid, move_data, context=context)

        for i in range(len(move_lines_data)):
            move_line = self._get_move_line(cr, uid, current_currency,
                                company_currency, partner_account_currency,
                                rate_date, move_lines_data[i], move_id,
                                move_data['journal_id'], move_date, context)

            #Codigo nuevo
            if 'reconciles_lines' in context:
                flag = True
                for line in context['reconciles_lines']:
                    if move_line['debit'] == line['converted_line_amount'] or \
                             move_line['credit'] == \
                                                line['converted_line_amount']:
                        if move_line['debit'] != 0:
                            move_line['debit'] = move_line['debit'] - \
                                                            line['descount']
                            flag = False
                            break
                        else:
                            move_line['credit'] = move_line['credit'] - \
                                                            line['descount']
                            flag = False
                            break
                if flag:
                    if move_line['debit'] != 0:
                        move_line['debit'] = move_line['amount_currency']
                    else:
                        move_line['credit'] = move_line['amount_currency']
            #Fin del codigo nuevo
            move_line_pool.create(cr, uid, move_line, context)

        # Lo postea
        move_pool.button_validate(cr, uid, [move_id], context)
        return move_id

#    def df_create_account_move(self, cr, uid, ids, document, state_from,
#                               state_to, doc_id, date, state_hist_id,
#                               context=None):
#        move_lines_data = self._account_select(cr, uid, doc_id, state_from,
#                                               state_to, context=context)
#
#        for move_line in move_lines_data:
#            for line in context['reconciles_lines']:
#                if move_line['debit'] == line['real_line_amount'] or \
#                         move_line['credit'] == line['real_line_amount']:
#                    if move_line['debit'] != 0:
#                        move_line['debit'] = move_line['debit'] - \
#                                                        line['descount']
#                        break
#                    else:
#                        move_line['credit'] = move_line['credit'] - \
#                                                        line['descount']
#                        break

#        if move_lines_data:
#            move_id = self.finance_document_create_account_move(cr, uid,
#                                       [doc_id], date, state_from, state_to,
#                                       move_lines_data, context=context)
#            if state_hist_id:
#                self.pool.get('df.finance.state.historic').write(cr, uid,
#                                         [state_hist_id], {'move_id': move_id})


    def sync_pay_lines(self, cr, uid, ids, context=None):
        """Create financial documents lines from the selected order lines.
        It create a financial document line for analytic account and financial
        indicator if exist more than one order line with a same analytic
        account and financial indicator, in this case the amount of the order
        line will sum to create a financial document line."""

        if context is None:
            context = {}
        flag = context.get('flag', False)
        if sync_lines_mutex.acquire(False) or flag:
            try:
                if isinstance(ids, (int, long)):
                    ids = [ids]
                for doc in self.browse(cr, uid, ids, context=context):
                    # obtain currently lines of the document
                    current_lines = []
                    if len(doc.line_ids):
                        for line in doc.line_ids:
                            if line.analytic_id:
                                current_lines.append((line.id,
                                          line.indicator_id.id,
                                        line.analytic_id.id,
                                        line.pay_ord_line_id.id,
                                        line.amount))
                            else:
                                current_lines.append((line.id,
                                          line.indicator_id.id,
                                        False, line.pay_ord_line_id.id,
                                        line.amount))
                    # compute term lines from reference document
                    term_lines = {}
                    if len(doc.pay_ord_line_ids):
                        for line in doc.pay_ord_line_ids:
                            if line.account_analytic_id:
                                term_lines.setdefault((line.id,
                                                   line.financial_id.id,
                                               line.account_analytic_id.id),
                                                      (line.receible_amount,
                                                      line.move_line1_id.id))
                            else:
                                term_lines.setdefault((line.id,
                                                   line.financial_id.id,
                                                        False),
                                                      (line.receible_amount,
                                                      line.move_line1_id.id))
                    # prepare for synchronization
                    lines = []
    #                    # remove lines that are not in reference lines
                    lines.extend([(2, line[0]) for line in \
                                  filter(lambda l: not (l[3], l[1], l[2]) in \
                                    term_lines.keys(), current_lines)])
                    line_indicators = \
                             [(line[3], line[1]) for line in current_lines]
                    if line_indicators:
                        lines.extend(
                                     [(0, 0,
                                       {'pay_ord_line_id': line[0][0],
                                        'indicator_id': line[0][1],
                                        'analytic_id': line[0][2] if \
                                                len(line[0]) > 2 else False,
                                        'amount': line[1][0],
                                        'advanced': \
                                        False if line[1][1] != False else True
                                      })
                                        for line in filter(lambda l: \
                                                       not (l[0][0], l[0][1])\
                                                       in line_indicators,
                                            term_lines.iteritems())
                                      ])
                    else:
                        lines.extend(
                                     [(0, 0,
                                       {'pay_ord_line_id': line[0][0],
                                        'indicator_id': line[0][1],
                                        'analytic_id': line[0][2] if \
                                                len(line[0]) > 2 else False,
                                        'amount': line[1][0],
                                        'advanced': \
                                        False if line[1][1] != False else True
                                        })
                                    for line in term_lines.iteritems()])
                    self.write(cr, uid, doc.id, {'line_ids': lines},
                               context=context)
            finally:
                sync_lines_mutex.release()

df_finance_document_inherited()


class df_treasury_effect_inherited(osv.osv):
    """Extend the effects document to create effect documents
    from a payment or recovery order lines."""

    _name = 'df.treasury.effect'
    _inherit = 'df.treasury.effect'

    def onchange_company_account(self, cr, uid, ids, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id, partner_company_id,
                                                endorsement_id, context=None):
        """Evaluate if all data are complete call method of the finance:
         document _evalue_complete_data."""

        if context is None:
            context = {}
        res = super(df_treasury_effect_inherited, self). \
                onchange_company_bank_account(cr, uid, ids,
                                                company_bank_account_id,
                                                 partner_company_id,
                                                endorsement_id, context)
        data = {}
        data['emmision_date'] = emmision_date
        data['partner_id'] = partner_id
        if partner_id:
            data['partner'] = self.pool.get('res.partner'). \
                                        browse(cr, uid, partner_id).supplier
        else:
            data['partner'] = None
        data['company_bank_account_id'] = company_bank_account_id
        data['partner_bank_account_id'] = partner_bank_account_id
        return self.pool.get('df.finance.document').\
            _evalue_complete_data(res, data, context)

    def onchange_emiss_date(self, cr, uid, ids, emmision_date,
                             partner_id, company_bank_account_id,
                              partner_bank_account_id,
                              payment_term, context=None):
        """Evaluate if all data are complete call method of the finance:
         document _evalue_complete_data"""

        if context is None:
            context = {}
        res = super(df_treasury_effect_inherited, self). \
                onchange_emission_date(cr, uid, ids, emmision_date,
                                                 payment_term, context)
        data = {}
        data['emmision_date'] = emmision_date
        data['partner_id'] = partner_id
        if partner_id:
            data['partner'] = self.pool.get('res.partner'). \
                                        browse(cr, uid, partner_id).supplier
        else:
            data['partner'] = None
        data['company_bank_account_id'] = company_bank_account_id
        data['partner_bank_account_id'] = partner_bank_account_id
        return self.pool.get('df.finance.document'). \
            _evalue_complete_data(res, data, context)

    def onchange_partner_id(self, cr, uid, ids, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id,
                              endorsement_id, context=None):
        """Evaluate if all data are complete call method of the finance:
         document _evalue_complete_data."""

        if context is None:
            context = {}
        res = super(df_treasury_effect_inherited, self). \
                onchange_partner(cr, uid, ids, company_id,
                                    company_bank_account_id, partner_id,
                                                    endorsement_id, context)
        data = {}
        data['emmision_date'] = emmision_date
        data['partner_id'] = partner_id
        if partner_id:
            data['partner'] = self.pool.get('res.partner'). \
                                        browse(cr, uid, partner_id).supplier
        else:
            data['partner'] = None
        data['company_bank_account_id'] = company_bank_account_id
        data['partner_bank_account_id'] = partner_bank_account_id
        return self.pool.get('df.finance.document'). \
            _evalue_complete_data(res, data, context)

    def onchange_partner_account(self, cr, uid, ids, company_id,
                              emmision_date, partner_id,
                              company_bank_account_id,
                              partner_bank_account_id,
                              endorsement_id, context=None):
        """Evaluate if all data are complete call method of the finance:
         document _evalue_complete_data."""

        if context is None:
            context = {}
        res = super(df_treasury_effect_inherited, self). \
                onchange_partner_bank_account(cr, uid, ids, partner_id,
                                               partner_bank_account_id,
                                               endorsement_id,
                                               context)
        data = {}
        data['emmision_date'] = emmision_date
        data['partner_id'] = partner_id
        if partner_id:
            data['partner'] = self.pool.get('res.partner'). \
                                        browse(cr, uid, partner_id).supplier
        else:
            data['partner'] = None
        data['company_bank_account_id'] = company_bank_account_id
        data['partner_bank_account_id'] = partner_bank_account_id
        return self.pool.get('df.finance.document'). \
            _evalue_complete_data(res, data, context)

    def onchange_payment_term(self, cr, uid, ids, payment_term, context=None):
        """If the effect document has terms then due date will be read only,
        and the document will has terms; the order and financial document
        lines will clean. If the effect document hasn't terms then due date
        not will be read only and the document hasn't terms; the terms list
        will clean."""

        dic_p = {}
        if context is None:
            context = {}
        if payment_term:
            dic_p = self._delete_items(cr, uid, ids, context=context)
            dic_p['readonly_due_date'] = True
            dic_p['have_term'] = True
            dic_p['pay_ord_line_ids'] = []
            dic_p['line_ids'] = []
        else:
            dic_p = self._delete_items(cr, uid, ids, context=context)
            dic_p['child_ids'] = []
            dic_p['readonly_due_date'] = False
            dic_p['have_term'] = False
        return {'value': dic_p}

    _columns = {
            'have_term': fields.boolean('Have term'),
        }

    def _check_lines(self, cr, uid, payment_term, line_ids, context=None):
        """This restriction not exist now. Always return True."""

        return True

    def _check_payment_order_details_line(self, cr, uid, ids, context=None):
        """If the effect hasn't terms then it must be at least one detail
         line."""

        obj = self.browse(cr, uid, ids[0])
        if not obj.payment_term:
            return len(obj.pay_ord_line_ids) > 0
        return True

    def _check_date_emmission_reception(self, cr, uid, ids, context=None):
        """Verify the effect's emission date is not less than the
        order line's reception date."""

        effect_emmission_date = self.browse(cr, uid, ids[0], context=context).\
                                    emission_date
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                            pay_ord_line_ids:
            po_reception_date = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, po_line_id.id, context=context). \
                    payment_order_reception_date
            if po_reception_date > effect_emmission_date:
                return False
        return True

    def _check_supplier_po_fd(self, cr, uid, ids, context=None):
        """Verify the effect's partner is equal than the order line's
         supplier."""

        effect_partner = self.browse(cr, uid, ids[0], context=context). \
                            partner_id.id
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                            pay_ord_line_ids:
            po_supplier = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, po_line_id.id, context=context). \
                    payment_order_partner.id
            if effect_partner != po_supplier:
                return False
        return True

    def _check_bank_account_po_fd(self, cr, uid, ids, context=None):
        """Verify the effect's company bank account is equal than the order
         line's company bank account."""

        effect_company_bank_account_id = self.browse(cr, uid, ids[0],
                                                context=context). \
                                                     company_bank_account_id.id
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                            pay_ord_line_ids:
            po_company_bank_account_id = self.pool. \
                get('df.payment.order.line'). \
                    browse(cr, uid, po_line_id.id, context=context). \
                                                payment_order_bank_account.id
            if effect_company_bank_account_id != po_company_bank_account_id:
                return False
        return True

    def _check_supplier_bank_account_po_fd(self, cr, uid, ids, context=None):
        """Verify the effect's partner bank account is equal than the order
         line's partner bank account."""

        effect_partner_bank_account_id = self.browse(cr, uid, ids[0],
                                                        context=context). \
                                                partner_bank_account_id.id
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                                                            pay_ord_line_ids:
            po_supplier_bank_account_id = self.pool. \
                get('df.payment.order.line').browse(cr, uid, po_line_id.id,
                                                    context=context). \
                                        payment_order_partner_bank_account.id
            if po_supplier_bank_account_id:
                if effect_partner_bank_account_id != \
                                po_supplier_bank_account_id:
                    return False
        return True

    def _check_unique_payment_orders_lines(self, cr, uid, ids, context=None):
        """In effects that have terms, verify the same order line is not
        related with more than one term."""

        terms = self.browse(cr, uid, ids[0], context=context).term_ids
        if terms:
            list_pay_order_lines = []
            for term in terms:
                for pay_ord_line in term.pay_ord_line_ids:
                    if pay_ord_line.id in list_pay_order_lines:
                        return False
                    list_pay_order_lines.append(pay_ord_line.id)
        return True

    def _sync_lines_effect(self, cr, uid, ids, context=None):
        """Create effect documents lines from the selected order lines.
        It create an effect line for analytic account and financial
        indicator. If exist more than one order line with a same analytic
        account and financial indicator the amount of the order
        line will sum to create a effect line."""

        if context is None:
            context = {}
        if sync_lines_mutex.acquire(False):
            try:
                if isinstance(ids, (int, long)):
                    ids = [ids]
                for doc in self.browse(cr, uid, ids, context=context):
                    payment_term = doc.payment_term
                    if doc.type in ['change_letter', 'be_payment']:
                        if payment_term == False:
                            current_lines = []
                            if len(doc.line_ids):
                                for line in doc.line_ids:
                                    if line.analytic_id:
                                        current_lines.append((
                                                      line.id,
                                                      line.indicator_id.id,
                                                      line.analytic_id.id,
                                                      line.pay_ord_line_id.id,
                                                      line.amount))
                                    else:
                                        current_lines.append((
                                                      line.id,
                                                      line.indicator_id.id,
                                                      False,
                                                      line.pay_ord_line_id.id,
                                                      line.amount))
                            # compute term lines from reference document
                            term_lines = {}
                            if len(doc.pay_ord_line_ids):
                                for line in doc.pay_ord_line_ids:
                                    if line.account_analytic_id:
                                        term_lines.setdefault((
                                                line.id, line.financial_id.id,
                                                line.account_analytic_id.id),
                                                      (line.amount,
                                                       line.move_line1_id.id))
                                    else:
                                        term_lines.setdefault((
                                                line.id, line.financial_id.id,
                                                                False),
                                                      (line.amount,
                                                       line.move_line1_id.id))
                            # prepare for synchronization
                            lines = []
        #                    # remove lines that are not in reference lines
                            lines.extend([(2, line[0]) for line in \
                                  filter(lambda l: not (l[3], l[1], l[2]) in \
                                        term_lines.keys(), current_lines)])
                            line_indicators = \
                                 [(line[3], line[1]) for line in current_lines]
                            if line_indicators:
                                lines.extend(
                                             [(0, 0,
                                               {'pay_ord_line_id': line[0][0],
                                                'indicator_id': line[0][1],
                                                'analytic_id': line[0][2] if \
                                                   len(line[0]) > 2 else False,
                                                'amount': line[1][0],
                                                'advanced': \
                                        False if line[1][1] != False else True
                                              })
                                                for line in filter(lambda l: \
                                                       not (l[0][0], l[0][1])\
                                                       in line_indicators,
                                                    term_lines.iteritems())
                                              ])
                            else:
                                lines.extend(
                                             [(0, 0,
                                               {'pay_ord_line_id': line[0][0],
                                                'indicator_id': line[0][1],
                                                'analytic_id': line[0][2] if \
                                                   len(line[0]) > 2 else False,
                                                'amount': line[1][0],
                                                'advanced': \
                                        False if line[1][1] != False else True
                                                })
                                           for line in term_lines.iteritems()])
                            self.write(cr, uid, doc.id, {'line_ids': lines},
                                       context=context)
                        else:
                            pay_ord_line_ids = \
                                    self.get_pay_ord_lines_from_terms(cr,
                                                             uid, ids,
                                                             context)
                            if pay_ord_line_ids:
                                pay_ord_lines = [[6, False, pay_ord_line_ids]]
                                context['flag'] = True
                            self.write(cr, uid, doc.id,
                                        {'pay_ord_line_ids': pay_ord_lines},
                                           context=context)
            finally:
                sync_lines_mutex.release()

    _constraints = [(_check_payment_order_details_line,
                  "Error: Have to exist at least one valid \
                    payment order detail line in the effect document.",
                    ['pay_ord_line_ids']),
                    (_check_date_emmission_reception,
                  "Error: All reception date´s payment order´s lines \
                    must be bigger than emmission date´s effect document.",
                    ['pay_ord_line_ids']),
                    (_check_supplier_po_fd,
                  "Error: All payment order´s suppliers \
                    must be equals than effect document´s partner.",
                    ['pay_ord_line_ids']),
                    (_check_bank_account_po_fd,
                  "Error: All payment order´s company bank accounts \
                    must be equals than effect document´s company bank  \
                        account.",
                    ['pay_ord_line_ids']),
                    (_check_supplier_bank_account_po_fd,
                  "Error: All payment order´s supplier bank accounts \
                    must be equals than effect document´s partner bank \
                        accounts.",
                    ['pay_ord_line_ids']),
                    (_check_unique_payment_orders_lines,
                    "Error! A  payment order detail line only must belong "
                    "to a term.",
                    ['term_ids']), ]

    def write(self, cr, uid, ids, vals, context=None):
        """ The details lines are synchronized. Check mark used in paid
        the order details lines if the document belong to treasury or cash
        area and the field advanced set False."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        result = super(df_treasury_effect_inherited, self). \
                                        write(cr, uid, ids, vals, context)
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.payment_term == False:
                self._sync_lines_effect(cr, uid, ids, context=context)
            else:
                self.pool.get('df.finance.document').sync_pay_lines(cr,
                                            uid, obj.document_id.id, context)
            var = ['cash', 'treasury']
            for line in obj.line_ids:
                if line.pay_ord_line_id:
                    if line.pay_ord_line_id.payment_order_id.provenance in var:
                        line.write({'advanced': False}, context=context)
                    line.pay_ord_line_id.write({'used_in_paid': True},
                                               context=context)
        return result

    def fields_view_get(self, cr, uid, view_id=None, view_type=None,
                         context=None, toolbar=False, submenu=False):
        """Configure form views in correspondence with the nature of the
        effect document."""

        res = super(df_treasury_effect_inherited,
                    self).fields_view_get(cr, uid, view_id,
                                                view_type, context=context,
                                                    toolbar=toolbar,
                                                        submenu=submenu)
        if context is None:
            context = {}
        if 'nature' in context:
            if view_type == 'form':
                doc = etree.XML(res['arch'])
                if context.get('nature') == 'debit':
                    node = doc.xpath("//page[@name='pay_ord_lines']")[0]
                    node.set('string', _("Payment order lines"))
                else:
                    node = doc.xpath("//page[@name='pay_ord_lines']")[0]
                    node.set('string', _("Recovery order lines"))
                res['arch'] = etree.tostring(doc)
        return res

    def get_pay_ord_lines_from_terms(self, cr, uid, ids, context=None):
        """If the effect document has terms, put the order lines from terms in
        a list of terms and return this list."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        for obj in self.browse(cr, uid, ids, context=context):
            pay_ord_lines = []
            terms = obj.term_ids
            for term in terms:
                for pay_ord_line in term.pay_ord_line_ids:
                    pay_ord_lines.append(pay_ord_line.id)
            return pay_ord_lines
        return None

    def effect_change_state(self, cr, uid, ids, state_to, date, observations,
                 context=None):
        """This method write the id of the accounting movement related with
        each effect line."""

        if context is None:
            context = {}
        result = super(df_treasury_effect_inherited, self). \
                effect_change_state(cr, uid, ids, state_to, date, observations,
                                    context=context)
        if result and ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if not obj.term_ids:
                flag = False
                actual_state = ' '
                if obj.state_historic_ids:
                    for historic in obj.state_historic_ids:
                        if historic.move_id.id:
                            flag = True
                            actual_state = historic.state_key
                            break
                if flag and actual_state != ' ':
                    state_hist_pool = \
                                    self.pool.get('df.finance.state.historic')
                    line_pool = self.pool.get('df.finance.document.line')
                    mov_line_pool = self.pool.get('account.move.line')
                    state_hist_id = []
                    for aux in obj.state_historic_ids:
                        state_hist_id.extend(state_hist_pool.search(cr, uid,
                                             [('state_key', '=', actual_state),
                                              ('id', '=', aux.id)],
                                                            context=context))
                    if state_hist_id:
                        state_hist_obj = state_hist_pool.browse(cr, uid,
                                                            state_hist_id[0],
                                                            context=context)
                        account_move_line_ids = []
                        for account_move_line_id in \
                                                state_hist_obj.move_id.line_id:
                            account_move_line_id = account_move_line_id.id
                            account_move_line_ids.append(account_move_line_id)
                        line_ids = []
                        for obj_line in obj.line_ids:
                            line_ids.append(obj_line.id)
                        for line_obj in line_pool.browse(cr, uid, line_ids,
                                                         context=context):
                            account_mov_line_id = mov_line_pool.search(cr,
                                                                       uid,
                                       ['|',
                                       ('debit', '=', line_obj.amount),
                                       ('credit', '=', line_obj.amount),
                                       ('id', 'in', account_move_line_ids),
                                       ('indicator_id', '=',
                                                 line_obj.indicator_id.id),
                                       ('analytic_account_id', '=',
                                                  line_obj.analytic_id.id),
                                       ], context=context)
                            if account_mov_line_id:
                                pay_ord_line_vals = {}
                                pay_ord_line_vals['move_line2_id'] = \
                                                    account_mov_line_id[0]
                                exist = \
                                  line_obj.pay_ord_line_id.move_line2_id.id
                                list_state = ['cancelled', 'expired',
                                              'annulled']
                                flag_ = False
                                if exist and line_obj.pay_ord_line_id.\
                                                        state != 'paid':
                                    flag_ = True
                                elif not exist or \
                                                actual_state in list_state:
                                    flag_ = True
                                if flag_:
                                    line_obj.pay_ord_line_id.\
                                                write(pay_ord_line_vals,
                                                        context=context)
        return result

df_treasury_effect_inherited()


class df_treasury_credit_letter_inherited(osv.osv):
    """Extend the credit letter document to create credit letter documents
    from a payment or recovery order lines."""

    _name = 'df.treasury.credit.letter'
    _inherit = 'df.treasury.credit.letter'

    def onchange_payment_ord_lines(self, cr, uid, ids, lines_ids,
                                                            context=None):
        """Sum the amount of all order detail lines related with the credit
        letter and set the field distributing to this value."""

        if context is None:
            context = {}
        res = {}
        amount = 0
        pay_ord_line_pool = self.pool.get('df.payment.order.line')
        for line in lines_ids[0][2]:
            if line:
                amount += pay_ord_line_pool.browse(cr, uid, line,
                                                       context=context).amount
        res['distributing'] = amount
        return {'value': res}

    def _check_lines(self, cr, uid, line_ids, context=None):
        """This restriction not exist now. Always return True."""

        return True

    def _check_details_lines(self, cr, uid, ids, context=None):
        """This restriction not exist now. Always return True."""

        return True

    def _check_date_emmission_reception(self, cr, uid, ids, context=None):
        """Verify the credit letter's emission date is not less than the
        order line's reception date."""

        credit_letter_emmission_date = self.browse(cr, uid, ids[0],
                                                        context=context). \
                                                            emission_date
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                                                            pay_ord_line_ids:
            po_reception_date = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, po_line_id.id, context=context). \
                    payment_order_reception_date
            if po_reception_date > credit_letter_emmission_date:
                return False
        return True

    def _check_partner_po_fd(self, cr, uid, ids, context=None):
        """Verify the effect's partner is equal than the order line's
         supplier."""

        credit_letter_partner = self.browse(cr, uid, ids[0], context=context).\
                                    partner_id.id
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                pay_ord_line_ids:
            po_supplier = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, po_line_id.id, context=context). \
                    payment_order_partner.id
            if credit_letter_partner != po_supplier:
                return False
        return True

    def _check_bank_account_po_fd(self, cr, uid, ids, context=None):
        """Verify the credit letter's company bank account is equal than the
        order line's company bank account."""

        credit_letter_company_bank_account_id = self.browse(cr, uid, ids[0],
                                                            context=context). \
                                                    company_bank_account_id.id
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                pay_ord_line_ids:
            po_company_bank_account_id = self.pool. \
                get('df.payment.order.line').browse(cr, uid, po_line_id.id,
                                                    context=context). \
                                                payment_order_bank_account.id
            if credit_letter_company_bank_account_id != \
                                    po_company_bank_account_id:
                return False
        return True

    def _check_partner_bank_account_po_fd(self, cr, uid, ids, context=None):
        """Verify the credit letter's partner bank account is equal than the
        order line's partner bank account."""

        credit_letter_partner_bank_account_id = self.browse(cr, uid, ids[0],
                                                            context=context). \
                                                    partner_bank_account_id.id
        for po_line_id in self.browse(cr, uid, ids[0], context=context). \
                                                            pay_ord_line_ids:
            po_partner_bank_account_id = self.pool. \
                get('df.payment.order.line').browse(cr, uid, po_line_id.id,
                                                    context=context).\
                                        payment_order_partner_bank_account.id
            if po_partner_bank_account_id:
                if credit_letter_partner_bank_account_id != \
                                     po_partner_bank_account_id:
                    return False
        return True

    def _check_unique_payment_orders_lines(self, cr, uid, ids, context=None):
        """Verify the same order line is not
        related with more than one term."""

        terms = self.browse(cr, uid, ids[0], context=context).credit_letter_ids
        if terms:
            list_pay_order_lines = []
            for term in terms:
                for pay_ord_line in term.pay_ord_line_ids:
                    if pay_ord_line.id in list_pay_order_lines:
                        return False
                    list_pay_order_lines.append(pay_ord_line.id)
        return True

    def _sync_lines_credit_letter(self, cr, uid, ids, context=None):
        """Create credit letter documents lines from the selected order lines.
        It create a credit letter line for analytic account and financial
        indicator. If exist more than one order line with a same analytic
        account and financial indicator the amount of the order
        line will sum to create a credit letter line."""

        if context is None:
            context = {}
        if sync_lines_mutex.acquire(False):
            try:
                if isinstance(ids, (int, long)):
                    ids = [ids]
                for doc in self.browse(cr, uid, ids, context=context):
                    credit_letter = doc.credit_letter_ids
                    if doc.type in ['credit_letter']:
                        if len(credit_letter) == 0:
                            current_lines = []
                            if len(doc.line_ids):
                                for line in doc.line_ids:
                                    if line.analytic_id:
                                        current_lines.append((
                                                      line.id,
                                                      line.indicator_id.id,
                                                      line.analytic_id.id,
                                                      line.pay_ord_line_id.id,
                                                      line.amount))
                                    else:
                                        current_lines.append((
                                                      line.id,
                                                      line.indicator_id.id,
                                                      False,
                                                      line.pay_ord_line_id.id,
                                                      line.amount))
                            # compute term lines from reference document
                            cl_lines = {}
                            if len(doc.pay_ord_line_ids):
                                for line in doc.pay_ord_line_ids:
                                    if line.account_analytic_id:
                                        cl_lines.setdefault((
                                               line.id,
                                               line.financial_id.id,
                                                line.account_analytic_id.id),
                                                    (line.amount,
                                                     line.move_line1_id.id))
                                    else:
                                        cl_lines.setdefault((
                                               line.id,
                                               line.financial_id.id,
                                                          False),
                                                    (line.amount,
                                                     line.move_line1_id.id))
                            # prepare for synchronization
                            lines = []
                            # remove lines that are not in reference lines
                            lines.extend([(2, line[0]) for line in \
                                  filter(lambda l: not (l[3], l[1], l[2]) in \
                                        cl_lines.keys(), current_lines)])
                            #retrieve indicator of each line for compare again
                            #reference line indicators
                            line_indicators = \
                                 [(line[3], line[1]) for line in current_lines]
                            # add term lines that has not been founded in lines
                            if line_indicators:
                                lines.extend([(0, 0,
                                               {'pay_ord_line_id': line[0][0],
                                                'indicator_id': line[0][1],
                                                'analytic_id': line[0][2] if \
                                                   len(line[0]) > 2 else False,
                                                 'amount': line[1][0],
                                                 'advanced': \
                                         False if line[1][1] != False else True
                                                 })
                                            for line in filter(lambda l: \
                                                       not (l[0][0], l[0][1])\
                                                            in line_indicators,
                                                    cl_lines.iteritems())])
                            else:
                                lines.extend(
                                             [(0, 0,
                                               {'pay_ord_line_id': line[0][0],
                                                'indicator_id': line[0][1],
                                                'analytic_id': line[0][2] if \
                                                   len(line[0]) > 2 else False,
                                                'amount': line[1][0],
                                                'advanced': \
                                        False if line[1][1] != False else True
                                                })
                                           for line in cl_lines.iteritems()])

                            self.write(cr, uid, doc.id, {'line_ids': lines},
                                       context=context)
                        else:
                            pay_ord_line_ids = \
                                self.get_pay_ord_lines_from_terms(cr,
                                                         uid, ids,
                                                         context)
                            if pay_ord_line_ids:
                                pay_ord_lines = [[6, False, pay_ord_line_ids]]
                                context['flag'] = True
                                self.write(cr, uid, doc.id,
                                        {'pay_ord_line_ids': pay_ord_lines},
                                               context=context)
            finally:
                sync_lines_mutex.release()

    _constraints = [(_check_date_emmission_reception,
                  "Error: All reception date´s payment order´s lines \
                    must be bigger than emmission date´s credit letter \
                     document.",
                    ['pay_ord_line_ids']),
                    (_check_partner_po_fd,
                  "Error: All payment order´s partners \
                    must be equals than credit letter document´s partner.",
                    ['pay_ord_line_ids']),
                    (_check_bank_account_po_fd,
                  "Error: All payment order´s company bank accounts \
                    must be equals than credit letter document´s company bank \
                     account.",
                    ['pay_ord_line_ids']),
                    (_check_partner_bank_account_po_fd,
                  "Error: All payment order´s partner bank accounts \
                    must be equals than credit letter document´s partner bank \
                     accounts.",
                    ['pay_ord_line_ids']),
                    (_check_details_lines,
                    "Error! Must be at least one detail line item in the "
                        "financial document.",
                    ['line_ids']),
                    (_check_unique_payment_orders_lines,
                    "Error! A  payment order detail line only must belong "
                    "to a term.",
                    ['credit_letter_ids']), ]

    def write(self, cr, uid, ids, vals, context=None):
        """ The details lines are synchronized. Check mark used in paid
        the order details lines if the document belong to treasury or cash
        area and the field advanced set False."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.credit_letter_ids:
                result = super(df_treasury_credit_letter_inherited, self). \
                                            write(cr, uid, ids, vals, context)
                if obj.pay_ord_line_ids:
                    self.pool.get('df.finance.document').sync_pay_lines(cr,
                                    uid, obj.document_id.id, context=context)
            else:
                result = super(df_treasury_credit_letter_inherited, self). \
                                            write(cr, uid, ids, vals, context)
                self._sync_lines_credit_letter(cr, uid, ids, context=context)
            var = ['cash', 'treasury']
            for line in obj.line_ids:
                if line.pay_ord_line_id:
                    if line.pay_ord_line_id.payment_order_id.provenance in var:
                        line.write({'advanced': False}, context=context)
                    line.pay_ord_line_id.write({'used_in_paid': True},
                                           context=context)
        return result

    def get_pay_ord_lines_from_terms(self, cr, uid, ids, context=None):
        """Put the order lines from terms in a list of terms and return this
        list."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
                ids = [ids]
        for obj in self.browse(cr, uid, ids, context=context):
            pay_ord_lines = []
            terms = obj.credit_letter_ids
            for term in terms:
                for pay_ord_line in term.pay_ord_line_ids:
                    pay_ord_lines.append(pay_ord_line.id)
            return pay_ord_lines
        return None

    def credit_letter_change_state(self, cr, uid, ids, state_to, date,
                                   observations, context=None):
        """This method write the id of the accounting movement related with
        each credit letter line."""

        if context is None:
            context = {}
        result = super(df_treasury_credit_letter_inherited, self). \
                credit_letter_change_state(cr, uid, ids, state_to, date,
                                           observations, context=context)
        if result and ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if  not obj.credit_letter_ids:
                flag = False
                actual_state = ' '
                if obj.state_historic_ids:
                    for historic in obj.state_historic_ids:
                        if historic.move_id.id:
                            flag = True
                            actual_state = historic.state_key
                            break
                if flag and actual_state != ' ':
                    state_hist_pool = \
                                    self.pool.get('df.finance.state.historic')
                    line_pool = self.pool.get('df.finance.document.line')
                    mov_line_pool = self.pool.get('account.move.line')
                    state_hist_id = []
                    for aux in obj.state_historic_ids:
                        state_hist_id.extend(state_hist_pool.search(cr, uid,
                                         [('state_key', '=', actual_state),
                                          ('id', '=', aux.id)],
                                                            context=context))
                    if state_hist_id:
                        state_hist_obj = state_hist_pool.browse(cr, uid,
                                                            state_hist_id[0],
                                                            context=context)
                        account_move_line_ids = []
                        for account_move_line_id in \
                                                state_hist_obj.move_id.line_id:
                            account_move_line_id = account_move_line_id.id
                            account_move_line_ids.append(account_move_line_id)
                        line_ids = []
                        for obj_line in obj.line_ids:
                            line_ids.append(obj_line.id)
                        for line_obj in line_pool.browse(cr, uid, line_ids,
                                                         context=context):
                            account_mov_line_id = mov_line_pool.search(cr,
                                                                       uid,
                                       ['|',
                                       ('debit', '=', line_obj.amount),
                                       ('credit', '=', line_obj.amount),
                                       ('id', 'in', account_move_line_ids),
                                       ('indicator_id', '=',
                                                 line_obj.indicator_id.id),
                                       ('analytic_account_id', '=',
                                                  line_obj.analytic_id.id),
                                       ], context=context)
                            if account_mov_line_id:
                                pay_ord_line_vals = {}
                                pay_ord_line_vals['move_line2_id'] = \
                                                    account_mov_line_id[0]
                                exist = \
                                  line_obj.pay_ord_line_id.move_line2_id.id
                                list_state = ['cancelled', 'expired',
                                              'annulled']
                                flag_ = False
                                if exist and line_obj.pay_ord_line_id.\
                                                        state != 'paid':
                                    flag_ = True
                                elif not exist or \
                                                actual_state in list_state:
                                    flag_ = True
                                if flag_:
                                    line_obj.pay_ord_line_id.\
                                                write(pay_ord_line_vals,
                                                        context=context)
        return result

df_treasury_credit_letter_inherited()


class df_change_state_step_inherited(osv.osv):
    """Extend the wizard shown when cancel, annul, or expire some financial
    document to incorporate some functionalities."""

    _name = 'df.change.state.step'
    _inherit = 'df.change.state.step'

    @staticmethod
    def _have_line_of_offer(pay_order_details_lines, context=None):
        """Return True if any order line related with the financial document
        haven't a account move line related. This is, if not exist any order
        detail line that comes from a commercial offer."""

        for line in pay_order_details_lines:
            if line.move_line1_id:
                return False
        return True

    def _hidden_button_form(self, cr, uid, context=None):
        """If the state of the financial document is annulled, expired or
        cancelled and if not exist any order detail line that comes from a
        commercial offer then hide some buttons that allow cancel, discard or
        approve the order lines."""

        if context == None:
            context = {}
        if 'type' and 'state_to' in context:
            type_ = context.get('type')
            state = context.get('state_to')
            document = None
            if 'document_id' in context:
                document = self.pool.get('df.finance.document'). \
                    browse(cr, uid, context.get('document_id'),
                           context=context)
            if document:
                if type_ in DOCUMENT_GROUP['treasury'] and \
                    state in ['annulled', 'expired', 'cancelled'] and \
                        self._have_line_of_offer(document.pay_ord_line_ids,
                                                  context=context):
                    return False
        return True

    _columns = {
                 'hide_btn':
                   fields.boolean("hide_btn")
                 }

    _defaults = {
                    'hide_btn': _hidden_button_form
                 }

    def save_state_information(self, cr, uid, ids, context=None):
        """Approve all order lines related with the financial document."""

        action_close = super(df_change_state_step_inherited, self). \
                save_state_information(cr, uid, ids, context)
        state = context.get('state_to')
        if state in ['annulled', 'expired', 'cancelled']:
            list_lines = self.pool.get(context['model']). \
                            browse(cr, uid, context['doc_id'], context). \
                                pay_ord_line_ids
            for line in list_lines:
                line.payment_order_line_approved(context=context)
        return action_close

    def save_state_information_approved(self, cr, uid, ids, context=None):
        """Call save_state_information method."""

        action_close = self.save_state_information(cr, uid, ids, context)
        return action_close

    def save_state_information_canceled(self, cr, uid, ids, context=None):
        """Cancel all order lines related with the financial document if
        not exist a line that comes from commercial offer else approve all
        order lines."""

        action_close = super(df_change_state_step_inherited, self). \
                save_state_information(cr, uid, ids, context)
        list_lines = self.pool.get(context['model']). \
                        browse(cr, uid, context['doc_id'], context). \
                            pay_ord_line_ids
        for line in list_lines:
            if not line.move_line1_id:
                line.payment_order_line_cancel(context=context)
            else:
                line.payment_order_line_approved(context=context)
        return action_close

    def save_state_information_discarded(self, cr, uid, ids, context=None):
        """Discard all order lines related with the financial document if
        not exist a line that comes from commercial offer else approve all
        order lines."""

        action_close = super(df_change_state_step_inherited, self). \
                save_state_information(cr, uid, ids, context)
        list_lines = self.pool.get(context['model']). \
                        browse(cr, uid, context['doc_id'], context). \
                            pay_ord_line_ids
        for line in list_lines:
            if not line.move_line1_id:
                line.payment_order_line_discarded(context=context)
            else:
                line.payment_order_line_approved(context=context)
        return action_close

df_change_state_step_inherited()


class df_treasury_statement_inherited(osv.osv):
    """Extend the wizard shown when cancel, annul, or expire some effect or
    credit letter to incorporate some functionalities."""

    _name = 'df.treasury.statement'
    _inherit = 'df.treasury.statement'

    @staticmethod
    def _have_line_of_offer(pay_order_details_lines, context=None):
        """Return True if any order line related with the financial document
        haven't a account move line related. This is, if not exist any order
        detail line that comes from a commercial offer."""

        for line in pay_order_details_lines:
            if line.move_line1_id:
                return False
        return True

    def _hidden_button_form(self, cr, uid, context=None):
        """If the state of the financial document is annulled, expired or
        cancelled and if not exist any order detail line that comes from a
        commercial offer then hide some buttons that allow cancel, discard or
        approve the order lines."""

        if context == None:
            context = {}
        if 'state_to' in context:
            state = context.get('state_to')
            document = None
            if 'document_id' in context:
                document = self.pool.get('df.finance.document'). \
                    browse(cr, uid, context.get('document_id'),
                           context=context)
            if document:
                if state in ['annulled', 'expired', 'cancelled'] and \
                        self._have_line_of_offer(document.pay_ord_line_ids,
                                                  context=context):
                    return False
        return True

    _columns = {
                 'hide_btn':
                   fields.boolean("hide_btn")
                 }

    _defaults = {
                    'hide_btn': _hidden_button_form
                 }

    def save_statement_data(self, cr, uid, ids, context=None):
        """Approve all order lines related with the financial document."""

        action_close = super(df_treasury_statement_inherited, self). \
                save_statement_data(cr, uid, ids, context)
        state = context.get('state_to')
        if state in ['annulled', 'expired', 'cancelled']:
            list_lines = self.pool.get(context['model']). \
                            browse(cr, uid, context['doc_id'], context). \
                                pay_ord_line_ids
            for line in list_lines:
                line.payment_order_line_approved(context=context)
        return action_close

    def save_state_information_approved(self, cr, uid, ids, context=None):
        """Call save_statement_data method."""

        action_close = self.save_statement_data(cr, uid, ids, context)
        return action_close

    def save_state_information_canceled(self, cr, uid, ids, context=None):
        """Cancel all order lines related with the financial document if
        not exist a line that comes from commercial offer else approve all
        order lines."""

        action_close = super(df_treasury_statement_inherited, self). \
                save_statement_data(cr, uid, ids, context)
        list_lines = self.pool.get(context['model']). \
                        browse(cr, uid, context['doc_id'], context). \
                            pay_ord_line_ids
        for line in list_lines:
            if line.move_line1_id:
                line.payment_order_line_cancel(context=context)
            else:
                line.payment_order_line_approved(context=context)
        return action_close

    def save_state_information_discarded(self, cr, uid, ids, context=None):
        """Discard all order lines related with the financial document if
        not exist a line that comes from commercial offer else approve all
        order lines."""

        action_close = super(df_treasury_statement_inherited, self). \
                save_statement_data(cr, uid, ids, context)
        list_lines = self.pool.get(context['model']). \
                        browse(cr, uid, context['doc_id'], context). \
                            pay_ord_line_ids
        for line in list_lines:
            if line.move_line1_id:
                line.payment_order_line_discarded(context=context)
            else:
                line.payment_order_line_approved(context=context)
        return action_close

df_treasury_statement_inherited()


class df_payment_order_line_inherited(osv.osv):
    """Extend order line model to add some functionalities."""

    _name = 'df.payment.order.line'
    _inherit = 'df.payment.order.line'

    def _line_blocked(self, cr, uid, ids, name, args, context):
        """Block the order lines that will can't be used in another financial
        document. The order line will block when it is related with a financial
        document that it state is not annulled, expired or cancelled; and
        line's pending amount is zero."""

        res = {}
        for line in self.browse(cr, uid, ids, context):
            if line.finc_doc_ids and line.pending_amount == 0:
                for fin_doc in line.finc_doc_ids:
                    if fin_doc.state not in ['annulled', 'expired',
                                                        'cancelled']:
                        if not 'deleting' in context:
                            res[line.id] = True
                            break
                        else:
                            res[line.id] = False
                            break
                    else:
                        res[line.id] = False
            else:
                res[line.id] = False
        return res

    def _doc2pay_ord_line(self, cr, uid, ids, context=None):
        """Return the line's document referenced"""

        result = {}
        for doc in self.pool.get('df.finance.document').browse(cr, uid,
                                                     ids, context=context):
            if len(doc.pay_ord_line_ids):
                for line in doc.pay_ord_line_ids:
                    result[line.id] = True
        return result.keys()

    def _receible_amount_compute(self, cr, uid, ids, field_name, args,
                                                            context=None):
        """Calculate the received amount. If order line's pending amount is
        zero then received amount will be equal than solicited amount else
        received amount will be equal than pending amount."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        result = {}
        # default values for the required documents
        # compute the receible amount according of each order line
        for line in self.browse(cr, uid, ids, context=context):
            if 'nature' in context:
                if context.get('nature') == 'credit' or \
                    context.get('nature') == 'income':
                    if line.pending_amount == 0:
                        result[line.id] = line.solicited_amount
                    else:
                        result[line.id] = line.pending_amount
                else:
                    result[line.id] = line.amount
        return result

    _columns = {
            'finc_doc_ids': fields. \
              many2many('df.finance.document', 'df_pay_ord_line_finc_line_rel',
                        'pay_ord_line_id', 'finc_doc_id', 'Finance documents'),
            'finc_doc_line_ids': fields. \
              one2many('df.finance.document.line', 'pay_ord_line_id',
                        'Finance documents'),
            'payment_order_is_debit': fields. \
                related('payment_order_id', 'is_debit',
                                    type='boolean', string='Is Debit'),
            'payment_order_code': fields. \
                related('payment_order_id', 'payment_order_number',
                                    type='char', string='Payment order'),
            'payment_order_reception_date': fields. \
                related('payment_order_id', 'reception_date', type='date',
                                                     string='Reception date'),
            'payment_order_partner': fields. \
                related('payment_order_id', 'partner_id', type='many2one',
                    relation='res.partner', string='Partner'),
            'payment_order_bank_account': fields. \
                related('payment_order_id', 'bank_account_id', type='many2one',
                    relation='res.partner.bank',
                                string='Company bank account'),
            'payment_order_partner_bank_account': fields. \
                related('payment_order_id', 'partner_bank_account_id',
                    type='many2one', relation='res.partner.bank',
                        string='Partner bank account'),
            'dummy': fields.boolean('Dummy'),
            'blocked': fields.function(_line_blocked,
                                        method=True,
                                        type='boolean',
                                        priority=10,
                                        store={
                                               'df.payment.order.line':
                                        (lambda s, c, u, i, ctx=None: i,
                                        ['finc_doc_ids', 'dummy'], 20),
                                               'df.finance.document':
                                        (_doc2pay_ord_line,
                                        ['pay_ord_line_ids', 'state'], 10)}),
            'receible_amount':
                    fields.function(_receible_amount_compute,
                                        string='Amount', type='float',
                                        method=True,
                                        help="Total amount to receive.",
                                        store={
                                            'df.payment.order.line':
                                            (lambda s, c, u, i, ctx=None: i,
                                            ['solicited_amount',
                                             'amount'],
                                            30),
                                            }),
        }

    _defaults = {
            'dummy': True,
            }

    def payment_order_line_cancel(self, cr, uid, ids, context=None):
        """Is execute when canceled a details line. Is all lines related with
        the order are canceled or discarded then the order
        is canceled too."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        for po_line in self.browse(cr, uid, ids, context=context):
            if 'module' in context:
                if context.get('module') == 'account.invoice':
                    for fin_doc in po_line.finc_doc_ids:
                        if fin_doc.state not in ['annulled', 'expired',
                                                                'cancelled']:
                            raise osv.except_osv(_('Error'),
                                    _("You can not cancel a detail line "
                                      "related with a live finance document."))
        return super(df_payment_order_line_inherited,
                            self).payment_order_line_cancel(cr, uid, ids,
                                                            context=context)

    def payment_order_line_approved(self, cr, uid, ids, context=None):
        """This method is executed when an order line is approved. If order
        line is related with a request line then the request line is approved
        and if the request in paid state, it state is changed to approved and
        payed amount is established to solicited amount if the difference
        between the request line's amount and order lines's amount is zero else
        payed amount is established to the difference between request line
        amount and order line amount. If order line is not related with a
        request line then the request state and the request line's state are
        changed they states to pending and payed amount is established to
        solicited amount if the difference between the request line's amount
        and order lines's amount is zero else payed amount is established to
        the difference between request line amount and order line amount."""

        for po_line in self.browse(cr, uid, ids, context=context):
            po_line.write({'state': 'approved',
                       'status_bar': 'approved'}, context=context)
            po_line.payment_order_id._create_status_history('approved',
                                                             context=context)
            po_line.payment_order_id.write({'state': 'approved',
                                            'status_bar': 'approved'},
                                                      context=context)
            if po_line.payment_request_line_id:
                if po_line.payment_request_line_id.payment_request_id. \
                    amount == po_line.payment_order_id.amount:
                    po_line.payment_request_line_id.write({'state': 'approved',
                                                'status_bar': 'approved'},
                                                          context=context)
                    if po_line.payment_request_line_id. \
                        payment_request_id.state in ['paid']:
                        po_line.payment_request_line_id.payment_request_id. \
                            _create_status_history('approved',
                                                         context=context)
                        payed_amount = po_line.payment_request_line_id.\
                            solicited_amount if po_line. \
                                payment_request_line_id.amount - \
                                 po_line.amount == 0 else \
                                    po_line.payment_request_line_id.amount \
                                     - po_line.amount
                        po_line.payment_request_line_id. \
                            write({'amount': payed_amount,
                                   'used_in_paid': False}, context=context)
                        po_line.payment_request_line_id.payment_request_id. \
                            write({'state': 'approved',
                                        'status_bar': 'approved'},
                                                          context=context)
                else:
                    po_line.payment_request_line_id.payment_request_id. \
                            _create_status_history('pending',
                                                         context=context)
                    payed_amount = po_line.payment_request_line_id.\
                            solicited_amount if po_line. \
                                payment_request_line_id.amount - \
                                 po_line.amount == 0 else \
                                    po_line.payment_request_line_id.amount \
                                     - po_line.amount
                    po_line.payment_request_line_id. \
                            write({'amount': payed_amount,
                                   'used_in_paid': False}, context=context)
                    po_line.payment_request_line_id.write({'state': 'pending',
                                                'status_bar': 'pending'},
                                                          context=context)
                    if po_line.payment_request_line_id. \
                        payment_request_id.state in ['paid']:
                        po_line.payment_request_line_id.payment_request_id. \
                            write({'state': 'pending',
                                                'status_bar': 'pending'},
                                                          context=context)

    def fields_view_get(self, cr, uid, view_id=None, view_type=None,
                         context=None, toolbar=False, submenu=False):
        """Configure the views depending of the nature of the document."""

        res = super(df_payment_order_line_inherited,
                            self).fields_view_get(cr, uid, view_id,
                                                view_type, context=context,
                                                    toolbar=toolbar,
                                                        submenu=submenu)
        if context is None:
            context = {}
        if 'nature' in context:
            doc = etree.XML(res['arch'])
            title = ""
            if context.get('nature') == 'debit':
                title = _('Payment order line')
                if 'amount' in res['fields']:
                    res['fields']['amount']['string'] = _('Amount payable')
                if view_type == 'search':
                    node = doc.xpath("//field[@name='payment_order_id']")[0]
                    node.set('string', _("Payment order"))
            else:
                title = _('Recovery order line')
                if 'amount' in res['fields']:
                    res['fields']['amount']['string'] = _('Amount receivable')
                if view_type == 'search':
                    node = doc.xpath("//field[@name='payment_order_id']")[0]
                    node.set('string', _("Recovery order"))
            doc.attrib['string'] = title
            res['arch'] = etree.tostring(doc)
        return res

    def write(self, cr, uid, ids, vals, context=None):
        """If the line field reconciled is True and exist move_line1_id and
        move_line2_id then call method: reconcile_partial."""

        if context is None:
            context = {}
        if isinstance(ids, int) or isinstance(ids, long):
            ids = [ids]
        result = super(df_payment_order_line_inherited, self).write(cr, uid,
                                                    ids, vals, context=context)
        for obj in self.browse(cr, uid, ids, context=context):
            if obj.payment_request_line_id and 'move_line2_id' in vals:
                obj.payment_request_line_id. \
                    write({'move_line2_id': vals['move_line2_id']},
                                                        context=context)
            if obj.reconciled:
                if obj.move_line1_id.id and obj.move_line2_id.id:
                    # reconcile lines
                    reconcile_partial_lines = \
                                    [obj.move_line1_id.id,
                                     obj.move_line2_id.id]
                    move_line_pool = self.pool.get('account.move.line')
                    for test in move_line_pool.browse(cr, uid,
                                                      reconcile_partial_lines,
                                                          context=context):
                        if test.reconcile_id:
                            return result
                    move_line_pool.reconcile_partial(cr, uid,
                                                    reconcile_partial_lines,
                                                    writeoff_acc_id=False,
                                                    writeoff_period_id=False,
                                                    writeoff_journal_id=False,
                                                    context=context)
        return result

df_payment_order_line_inherited()


class df_payment_request_line_inherited(osv.osv):
    """Extend request line model to add some functionalities."""

    _name = 'df.payment.request.line'
    _inherit = 'df.payment.request.line'

    def write(self, cr, uid, ids, vals, context=None):
        """If the line field reconciled is True and exist move_line1_id and
        move_line2_id then call method: reconcile_partial."""

        if context is None:
            context = {}
        if isinstance(ids, int) or isinstance(ids, long):
            ids = [ids]
        result = super(df_payment_request_line_inherited, self).write(cr, uid,
                                                    ids, vals, context=context)
        for obj in self.browse(cr, uid, ids, context=context):
            if obj.reconciled:
                if obj.move_line1_id.id and obj.move_line2_id.id:
                    # reconcile lines
                    reconcile_partial_lines = \
                                    [obj.move_line1_id.id,
                                     obj.move_line2_id.id]
                    move_line_pool = self.pool.get('account.move.line')
                    for test in move_line_pool.browse(cr, uid,
                                                      reconcile_partial_lines,
                                                          context=context):
                        if test.reconcile_id:
                            return result
                    move_line_pool.reconcile_partial(cr, uid,
                                                    reconcile_partial_lines,
                                                    writeoff_acc_id=False,
                                                    writeoff_period_id=False,
                                                    writeoff_journal_id=False,
                                                    context=context)
        return result

df_payment_request_line_inherited()


class df_payment_order_inherited(osv.osv):
    """Extend df.payment.order model."""

    _name = 'df.payment.order'
    _inherit = 'df.payment.order'

    def _func_related_financial_docs(self, cr, uid, ids, field_name=None,
                                         arg=False, context=None):
        """Return all ids of the financial documents that contain at least one
        order detail line belong to current order."""

        res = {}
        if ids:
            payment_order_lines_ids = self.pool.get('df.payment.order.line'). \
                        search(cr, uid, [('payment_order_id', '=', ids[0])])
            result_list = []
            for payment_order_lines_id in payment_order_lines_ids:
                finance_docs = self.pool.get('df.payment.order.line'). \
                                    browse(cr, uid, payment_order_lines_id). \
                                        finc_doc_ids
                for fin_doc in finance_docs:
                    if fin_doc.id not in result_list:
                        result_list.append(fin_doc.id)
            res[ids[0]] = result_list
        return res

    _columns = {
                'finance_doc_ids':
                        fields.function(_func_related_financial_docs,
                                        type='one2many',
                                        string='Payment details',
                                        relation='df.finance.document'),
                }

    def fields_view_get(self, cr, uid, view_id=None, view_type=None,
                         context=None, toolbar=False, submenu=False):
        """Configure form view depends the nature of the document."""

        res = super(df_payment_order_inherited,
                                self).fields_view_get(cr, uid, view_id,
                                                view_type, context=context,
                                                    toolbar=toolbar,
                                                        submenu=submenu)
        if context is None:
            context = {}
        if 'nature' in context:
            if view_type == 'form':
                doc = etree.XML(res['arch'])
                if context.get('nature') == 'debit':
                    node = doc.xpath("//page[@name='details']")
                    if node:
                        node = node[0]
                        node.set('string', _("Payments Details"))
                else:
                    node = doc.xpath("//page[@name='details']")
                    if node:
                        node = node[0]
                        node.set('string', _("Recovery Details"))
                res['arch'] = etree.tostring(doc)
        return res

df_payment_order_inherited()


class df_finance_document_line_inherited(osv.osv):
    """Extend the finance document line class and add some field."""

    _name = "df.finance.document.line"
    _inherit = "df.finance.document.line"

    _columns = {
            'pay_ord_line_id': fields.many2one('df.payment.order.line',
                                                    'Payment Order Line'),
            'is_debit': fields.related('document_id', 'is_debit',
                                    type='boolean'),
            'is_correct_document': fields.related('document_id',
                                                'is_correct_document',
                                                type='boolean'),
            'have_operation': fields.related('document_id', 'have_operation',
                                   type='boolean'),
            'have_advanced': fields.related('document_id', 'have_advanced',
                                   type='boolean'),
    }

df_finance_document_line_inherited()
