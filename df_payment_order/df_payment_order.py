#-*- coding:utf-8 -*-
'''
Created on 13/12/2012

@author: DESOFT
'''

from osv import fields, osv
from tools.amount_to_text import *
from tools import amount_to_text_en
from openerp.addons.df_finance.df_amount_to_text_en import *
from openerp.addons.df_finance.df_amount_to_text_es import *
from datetime import datetime
from tools.translate import _
from osv import orm
#from mx.DateTime.DateTime import today
from string import lower
from lxml import etree

add_amount_to_text_function('es', amount_to_text_es)
amount_to_text_en._translate_funcs.update({'es': amount_to_text_es})
add_amount_to_text_function('en', amount_to_text_enx)
amount_to_text_en._translate_funcs.update({'en': amount_to_text_enx})


class df_payment_order_state_historic(osv.osv):
    """
    This class allow store the historical state of a payment or recovery
    order.
        payment_ord_id: type many2one
        state: type function(char) 
    """

    _name = 'df.finance.state.historic'
    _inherit = 'df.finance.state.historic'

    def _get_state(self, cr, uid, ids, field_name, args, context=None):
        """This function _get_state: Return the state name.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the state for each record."""

        if 'payment_order' in context:
            if context.get('payment_order'):
                result = {}
                PO_STATUS = [['draft', _('Request')],
                             ['open', _('Open')],
                             ['pending', _('Pending')],
                             ['approved', _('Approved')],
                             ['rejected', _('Rejected')],
                             ['pend_reconciled', _('Pending reconciled')],
                             ['discarded', _('Discarded')],
                             ['received', _('Received')],
                             ['paid', _('Paid')]]
                for sts_hist in self.browse(cr, uid, ids, context=context):
                    for i in range(len(PO_STATUS)):
                        if PO_STATUS[i][0] == sts_hist.state_key:
                            state_name = _(PO_STATUS[i][1])
                            result[sts_hist.id] = _(state_name)
                            break
                return result
        else:
            return super(df_payment_order_state_historic, self).\
                        _get_state(cr, uid, ids, field_name, args, context)

    _columns = {
            'payment_ord_id': fields.many2one('df.payment.order',
                                        'Payment order', required=False,
                                        ondelete='cascade'),
            'state':
                    fields.function(_get_state, string='State Name',
                                    type='char', method=True, size=64),
                }

df_payment_order_state_historic()


class df_payment_order(osv.osv):
    """
    This class manage payment an recovery order than are utilized to do
    payments and receives.
    name: type function(char), Name of the payment order compose by type short
                            description, code and partner.
    payment_request_id: type many2one
    company_id: type many2one
    partner_company_id: type integer
    payment_request_type_id: type many2one, Type of request associated with
    the order.
    payment_order_number: type char, Identification number of the order.
    payment_request_number: type char, Identification number of the request.
    emission_date': type date, Date it was issued the order.
    reception_date: type date, Date it was received the order.
    partner_id: type many2one, Partner who is making the request.
    partner_bank_account_id: type many2one, Bank account associated with the
                                        partner.
    bank_account_id: type many2one, Prognosis Bank account.
    detail_lines_ids: type one2many
    amount: type function(float), Total amount.
    payed_amount: type function(float), Total amount due.
    pending_amount: type function(float), Total pending amount due.
    dummy: type boolean
    is_employee: type boolean
    is_debit: type boolean
    pay_ord_currency: type integer
    payment_order_type_currency: type related(many2one)
    state_historic_ids: type one2many
    solicited_amount: type float
    observations: type text
    provenance: type selection, Module that comes the order.
    letter_amount: type function, Total amount due in letter.
    payment_order_id: type many2one, Reference order
    state: type selection
    status_bar: type selection
    type_doc: type char
    hide_btn_pending: type function(boolean)
    hide_btn_paid: type function(boolean)
    hide_btn_received: type function(boolean)
    hide_btn_approved: type function(boolean)
    _check_reception_date: The reception date can't less than the
                            emission date.
    _check_details_line: Have to exist at least one valid detail line
                            in the payment order.
    _check_company_bank_account: -The company bank account has to be in
                                     the currency below to the payment order
                                     type.
                                -The company bank account cant be
                                    closed.
    _check_reference_payment_order: The reference payment order has to
                                     be in different currency that the current
                                    payment order.
    _check_partner: The provider is not correct. Verify that the
                     selected vendor is provider type if the selected
                     provenance is Purchase, otherwise the provider must
                     be of type employee.
    _check_partner_bank_account: The partner bank account selected don´t
                                 below to the partner selected.
   """

    _name = 'df.payment.order'
    _rec_name = 'name'
    _order = "reception_date asc"

    def _name_fnc(self, cr, uid, ids, field_name, args, context=None):
        """This function _name_fnc: Returns the name of the order in the follow
        structure: Order number - Partner name, in case that the order has not
        a name will appear: This order are in draft.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the name for each order."""

        result = {}
        for payment_ord in self.browse(cr, uid, ids, context=context):
            if payment_ord.partner_id:
                if payment_ord.payment_request_type_id:
                    name = payment_ord.payment_request_type_id. \
                        short_description \
                        + ' - ' + payment_ord.payment_order_number \
                        + ' - ' + payment_ord.partner_id.name
                else:
                    if payment_ord.payment_order_number:
                        name = payment_ord.payment_order_number \
                            + ' - ' + payment_ord.partner_id.name
                    else:
                        name = _("This order are in draft")
            else:
                name = payment_ord.payment_request_type_id.short_description \
                    + ' - ' + payment_ord.payment_order_number
            result[payment_ord.id] = name
        return result

    def _payed_amount_compute(self, cr, uid, ids, field_name, args,
                                                            context=None):
        """This function _payed_amount_compute: Return the sum of the
        difference between the solicited amount and the pending amount of the
        details lines paid or received.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the payed amount for each order"""

        result = {}
        for payment_ord in self.browse(cr, uid, ids, context=context):
            total_amount = 0.00
            if payment_ord.detail_lines_ids:
                for line in payment_ord.detail_lines_ids:
                    if line.state == 'paid' or line.state == 'received' \
                         or line.used_in_paid:
                        total_amount += \
                                    line.solicited_amount - line.pending_amount
            result[payment_ord.id] = total_amount
        return result

    def _pending_amount_compute(self, cr, uid, ids, field_name, args,
                                                            context=None):
        """This function _pending_amount_compute: Return the sum of the pending
        amount of the details lines.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the pending amount for each order"""

        result = {}
        for payment_ord in self.browse(cr, uid, ids, context=context):
            pending_amount = 0.00
            if payment_ord.detail_lines_ids:
                for line in payment_ord.detail_lines_ids:
                    pending_amount += line.pending_amount
            result[payment_ord.id] = pending_amount
        return result

    def _amount_compute(self, cr, uid, ids, field_name, args, context=None):
        """This function _amount_compute: Return the total amount according to
        each line amount.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the total amount for each order"""

        lang = ((self.pool.get('res.users').browse(cr, uid, uid,
                        context=context).context_lang).split('_')[0]).strip()
        result = {}
        # default values for the required documents
        # compute the amount and amount_letter according to his lines
        for payment_ord in self.browse(cr, uid, ids, context=context):
            # if the document has line sum the amount of each
            total_amount = 0.00
            if payment_ord.detail_lines_ids:
                for line in payment_ord.detail_lines_ids:
                    if line.solicited_amount > 0.00:
                        total_amount += line.solicited_amount
                    else:
                        total_amount += line.amount
            # obtain the company currency or if present the
            #bank account currency for amount_letter calculation
            # the bank account currency is the same as
            #(related field) the bank account journal
            currency = payment_ord.company_id.currency_id
            if payment_ord.bank_account_id and \
                                payment_ord.bank_account_id.currency_id:
                currency = payment_ord.bank_account_id.currency_id
            letter_amount = amount_to_text(total_amount, lang, currency.symbol)
            result[payment_ord.id] = {'amount': total_amount,
                                   'letter_amount': letter_amount}
        return result

    def onchange_check_emission_date(self, cr, uid, ids, emission_date,
                                     context=None):
        """This function onchange_check_emission_date: Verify the emission
        date not be bigger than today.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param emission_date: Emission date of the order,
        @param context: context arguments, like lang, time zone,
        @return: Returns None.
        @exceptions: if emission date is bigger than today."""

        if context is None:
            context = {}
        if emission_date:
            today = datetime.strftime(datetime.today(), '%Y-%m-%d')
            if emission_date > today:
                raise osv.except_osv(_('Error'), _("The emission date "
                                                   "can't bigger than today."))

    def onchange_check_reception_date(self, cr, uid, ids, emission_date,
                                             reception_date, context=None):
        """This function onchange_check_reception_date: Verify the reception
        date not be lower that the emission date.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param emission_date: Emission date of the order,
        @param reception_date: Reception date of the order,
        @param context: context arguments, like lang, time zone,
        @return: Returns None.
        @exceptions: if emission date is bigger than reception date."""

        if context is None:
            context = {}
        if reception_date and emission_date:
            if reception_date < emission_date:
                raise osv.except_osv(_('Error'), _("The reception date "
                                        "can't less than the emission date."))

    def onchange_company_id(self, cr, uid, ids, company_id, bank_account_id,
                            context=None):
        """This function onchange_company_id: Write the value of the field
        partner_company_id when change the field company_id.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param company_id: Company id,
        @param bank_account_id: Company bank account id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with a key value with the affected
        fields."""

        if context is None:
            context = {}
        partner_id = self.pool.get('res.company'). \
                browse(cr, uid, company_id).partner_id.id
        return {'value': {'partner_company_id': partner_id}}

    def onchange_provenance(self, cr, uid, ids, provenance, context=None):
        """This function onchange_provenance: Determine the values that can be
        obtain by the field partner_id. This values depends of the provenance
        and nature of the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param provenance: Business area from where the order originates,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with a key value with the affected
        fields and a key domains with the restrictions by field."""

        res = {}
        if context is None:
            context = {}
        res['partner_id'] = None
        domain = []
        if provenance == 'treasury':
            idss = []
            if 'nature' in context:
                if context['nature'] == 'debit':
                    idss.append(self.pool.get('res.partner').search(cr, uid,
                                        [('supplier', '=', True)], limit=1))
                    domain.extend(['|', ('supplier', '=', True),
                                   ('employee', '=', True)])
                elif context['nature'] == 'credit':
                    idss.append(self.pool.get('res.partner').search(cr, uid,
                                        [('customer', '=', True)], limit=1))
                    domain.append(('customer', '=', True))
            if idss:
                res['partner_id'] = idss[0]
        elif provenance == 'payroll':
            domain.append(('employee', '=', True))
            idss = []
            idss.append(self.pool.get('res.partner').search(cr, uid,
                                        [('employee', '=', True)], limit=1))
            if idss:
                res['partner_id'] = idss[0]
        return {'value': res, 'domain': {'partner_id': domain}}

    def onchange_payment_request_type_id(self, cr, uid, ids,
                                 partner_company_id, payment_request_type_id,
                                 partner_id, context=None):
        """This function onchange_payment_request_type_id: Determine the values
        that can be obtain by the fields bank_account_id and
        partner_bank_account_id. This values depends of the selected request
        type.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param partner_company_id: Partner id of the company.,
        @param payment_request_type_id: Request type id.,
        @param partner_id: Partner id.,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with a key value with the affected
        fields."""

        res = {}
        if payment_request_type_id:
            if context is None:
                context = {}
            res['bank_account_id'] = None
            currency_id = self.pool.get('df.payment.request.type'). \
                            browse(cr, uid, payment_request_type_id). \
                                                            currency_id.id
            res['pay_ord_currency'] = currency_id
            #search the company bank accounts
            idss = self.pool.get('res.partner.bank').search(cr, uid,
                                        [('default_for_currency', '=', True),
                                    ('partner_id', '=', partner_company_id),
                                         ('currency', '=', currency_id),
                                         ('close_account', '=', False)],
                                                            limit=1)
            if not idss:
                idss = self.pool.get('res.partner.bank').search(cr, uid,
                                    [('partner_id', '=', partner_company_id),
                                         ('currency', '=', currency_id),
                                         ('close_account', '=', False)],
                                                                limit=1)
                if idss:
                    res['bank_account_id'] = idss[0]
            else:
                res['bank_account_id'] = idss[0]
            if partner_id:
                res['partner_bank_account_id'] = None
                #search the partner bank accounts
                idss = self.pool.get('res.partner.bank').search(cr, uid,
                                        [('default_for_currency', '=', True),
                                         ('partner_id', '=', partner_id),
                                         ('close_account', '=', False)],
                                                                limit=1)
                if not idss:
                    idss = self.pool.get('res.partner.bank').search(cr, uid,
                                            [('partner_id', '=', partner_id),
                                             ('close_account', '=', False)],
                                                                    limit=1)
                    if idss:
                        res['partner_bank_account_id'] = idss[0]
                else:
                    res['partner_bank_account_id'] = idss[0]
        return {'value': res}

    def onchange_partner_id(self, cr, uid, ids, partner,
                            payment_request_type_id, provenance, context=None):
        """This function onchange_partner_id: Determine the values can be
        obtain by the fields partner_id and partner_bank_account_id. This
        values depends of the provenance, request type selected and nature of
        the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param partner: Partner id,
        @param payment_request_type_id: Request type id,
        @param provenance: Business area from where the order originates.,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with a key value with the affected
        fields."""

        res = {}
        if context is None:
            context = {}
        res['partner_bank_account_id'] = None
        if partner and provenance:
            partner_obj = self.pool.get('res.partner').browse(cr, uid, partner,
                                                              context=context)
            if provenance == 'payroll':
                if not partner_obj.employee:
                    res['partner_id'] = None
            elif provenance == 'treasury':
                if 'nature' in context:
                    if context['nature'] == 'debit':
                        if not partner_obj.supplier and not \
                                                         partner_obj.employee:
                            res['partner_id'] = None
                    elif context['nature'] == 'credit':
                        if not partner_obj.customer:
                            res['partner_id'] = None
        if payment_request_type_id:
            currency_id = self.pool.get('df.payment.request.type'). \
                            browse(cr, uid, payment_request_type_id).\
                                currency_id.id
            idss = self.pool.get('res.partner.bank').search(cr, uid,
                                        [('default_for_currency', '=', True),
                                         ('partner_id', '=', partner),
                                         ('currency', '=', currency_id),
                                         ('close_account', '=', False)],
                                                            limit=1)
            if not idss:
                idss = self.pool.get('res.partner.bank').search(cr, uid,
                                        [('partner_id', '=', partner),
                                         ('currency', '=', currency_id),
                                         ('close_account', '=', False)],
                                                                limit=1)
                if idss:
                    res['partner_bank_account_id'] = idss[0]
            else:
                res['partner_bank_account_id'] = idss[0]
        return {'value': res}

    def onchange_lines_ids(self, cr, uid, ids, lines, context=None):
        """This function onchange_lines_ids: Verify all the amounts of the
        details lines. The amount of a detail line has to be bigger than zero
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param lines: the order lines related with the current order,
        @param context: context arguments, like lang, time zone,
        @return: Returns None.
        @exceptions: If set amount is lower or equal than cero."""

        if context == None:
            context = {}
        if lines:
            for line in lines:
                if line[2]:
                    if 'amount' in line[2]:
                        if line[2]['amount'] <= 0:
                            raise osv.except_osv(_("Error"),
                                 _("The detail line amount has to be "
                                   "bigger than cero."))

    def _get_nature(self, cr, uid, context=None):
        """This function _get_nature: Return the nature of the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if nature is debit else False.
        """

        if context == None:
            context = {}
        if 'nature' in context:
            return context.get('nature') == 'debit'
        return False

    def _line2order(self, cr, uid, ids, context=None):
        """This function _line2order: Return the payment order lines ids.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the keys that change."""

        result = {}
        for order_line in self.pool.get('df.payment.order.line').browse(cr,
                                                    uid, ids, context=context):
            result[order_line.payment_order_id.id] = True
        return result.keys()

    def _status_bar(self, cr, user, context=None):
        """This function _status_bar: Return the values will appear in the
        status bar. This values depends of the nature of the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current users ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a list with the states."""

        if context is None:
            context = {}
        res = []
        if 'nature' in context:
            if context.get('nature') == 'credit':
                res.insert(len(res), ('draft', _('Request'))),
                res.insert(len(res), ('open', _('Open'))),
                res.insert(len(res), ('approved', _('Approved')))
                res.insert(len(res), ('discarded', _('Discarded')))
                res.insert(len(res), ('pend_reconciled',
                                                _('Pending reconciled')))
                res.insert(len(res), ('received', _('Received')))
            else:
                res.insert(len(res), ('open', _('Open'))),
                res.insert(len(res), ('pending', _('Pending')))
                res.insert(len(res), ('approved', _('Approved')))
                res.insert(len(res), ('rejected', _('Rejected')))
                res.insert(len(res), ('discarded', _('Discarded')))
                res.insert(len(res), ('paid', _('Paid')))
        return res

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        """This function _hidden_button_form: Determine the change state
        buttons will shows. The buttons will shows depends of the nature of
        the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the keys that change."""

        res = {}
        values = {'hide_btn_pending': True, 'hide_btn_paid': True,
                 'hide_btn_received': True, 'hide_btn_approved': True}
        pool_module = self.pool.get('ir.module.module')
        module_treasury = 'df_treasury'
        module_treasury_ids = pool_module.search(cr, uid,
                                              [('name', '=', module_treasury),
                                               ('state', 'in', ['installed'])])
        documents = self.browse(cr, uid, ids)
        for document in documents:
            if 'nature' in context:
                states = values.copy()
                state_from = document.state
                if context.get('nature') == 'credit':
                    if state_from == 'open':
                        states['hide_btn_approved'] = False
                    if state_from == 'approved' and \
                                        len(module_treasury_ids) == 0:
                        states['hide_btn_received'] = False
                else:
                    if state_from == 'open' or state_from == 'rejected':
                        states['hide_btn_pending'] = False
                    if state_from == 'pending':
                        states['hide_btn_approved'] = False
                    if state_from == 'approved' and \
                                        len(module_treasury_ids) == 0:
                        states['hide_btn_paid'] = False
                res[document.id] = states
        return res

    _columns = {
                'name':
                    fields.function(_name_fnc,
                                    string='Name',
                                    type='char', method=True,
                                    help="Name of the payment order"
                                    " compose by type short description,"
                                    " code and partner.",
                                    store=True),
                'payment_request_id':
                    fields.many2one('df.payment.request', 'Payment request'),
                'company_id':
                    fields.many2one('res.company', 'Company',
                                    required=True),
                'partner_company_id':
                    fields.integer('partner_company_id'),
                'payment_request_type_id':
                    fields.many2one('df.payment.request.type',
                                    'Payment request type',
                            help="Type of request associated with the order."),
                'payment_order_number':
                    fields.char('Payment order number', size=64,
                                help="Identification number of the order."),
                'payment_request_number':
                    fields.char('Payment request number', size=64,
                                help="Identification number of the request."),
                'emission_date':
                    fields.date('Emission date', required=True,
                                help="Date it was issued the order."),
                'reception_date':
                    fields.date('Reception date', required=True,
                                help="Date it was received the order."),
                'partner_id':
                    fields.many2one('res.partner', 'Partner',
                                    help="Partner who is making the request."),
                'partner_bank_account_id':
                    fields.many2one('res.partner.bank', 'Partner bank account',
                            help="Bank account associated with the partner."),
                'bank_account_id':
                    fields.many2one('res.partner.bank', 'Company bank account',
                                    help="Prognosis Bank account."),
                'detail_lines_ids':
                    fields.one2many('df.payment.order.line',
                                    'payment_order_id', 'Detail lines',
                                    required=True),
                'amount':
                    fields.function(_amount_compute, string='Amount',
                                    type='float', multi='amount_compute',
                                    method=True, priority=20,
                                    help="Total amount."),
                'payed_amount':
                    fields.function(_payed_amount_compute,
                                    string='Payed amount', priority=10,
                                    type='float', method=True,
                                    help="Total amount due.",
                                    store={
                                           'df.payment.order':
                                           (lambda s, c, u, i, ctx=None: i,
                                           ['detail_lines_ids'], 20),
                                           'df.payment.order.line':
                                           (_line2order, ['state',
                                                          'amount',
                                                          'payment_order_id',
                                                          ], 10),
                                           }),
                'pending_amount':
                     fields.function(_pending_amount_compute,
                                     string='Pending amount', priority=15,
                                     type='float', method=True,
                                     help="Total pending amount due.",
                                     store={
                                             'df.payment.order':
                                             (lambda s, c, u, i, ctx=None: i,
                                             ['amount', 'state',
                                              'detail_lines_ids',
                                              'dummy'], 20),
                                             'df.payment.order.line':
                                             (_line2order, ['amount',
                                                            'state'
                                                            ], 10),
                                             }),
                'dummy':
                    fields.boolean('dummy', invisible=True),
                'is_employee':
                    fields.boolean("Is employee", size=10),
                'is_debit':
                    fields.boolean('Is debit'),
                'pay_ord_currency':
                    fields.integer('pay_ord_currency'),
                'payment_order_type_currency':
                    fields.related('payment_request_type_id', 'currency_id',
                                   type='many2one', relation='res.currency',
                                   store=True,
                                   string='Payment order type currency'),
                'state_historic_ids':
                    fields.one2many('df.finance.state.historic',
                                    'payment_ord_id',
                                    'State historic', required=False,
                                    readonly=True, ondelete='cascade'),
                'solicited_amount':
                    fields.float('Amount solicited'),
                'observations':
                    fields.text('Observations'),
                'provenance':
                    fields.selection([('treasury', _('Treasury'))],
                                     'Provenance', select=True, required=True,
                                     readonly=True,
                                     help="Module that comes the order."),
                'letter_amount':
                    fields.function(_amount_compute, string='Letter amount',
                                    type='text', size=255,
                                    multi='amount_compute', method=True,
                                    help="Total amount due in letter."),
                'payment_order_id':
                    fields.many2one('df.payment.order',
                                    'Reference payment order',
                                    states={'draft': [('invisible', False)]},
                                    help="Reference order"),
                'state':
                    fields.selection([
                                      ('draft', 'Request'),
                                      ('open', 'Open'),
                                      ('pending', 'Pending'),
                                      ('approved', 'Approved'),
                                      ('rejected', 'Rejected'),
                                      ('discarded', 'Discarded'),
                                      ('pend_reconciled',
                                                'Pending reconciled'),
                                      ('paid', 'Paid'),
                                      ('received', 'Received')
                                      ], 'State', select=True, readonly=True),
                'status_bar':
                    fields.selection(_status_bar, 'Status Bar'),
                'type_doc':
                    fields.char('Document type', size=64),
                'hide_btn_pending':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button pending', multi="show_btn_form"),
                'hide_btn_paid':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button paid', multi="show_btn_form"),
                'hide_btn_received':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button received', multi="show_btn_form"),
                'hide_btn_approved':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button approved', multi="show_btn_form"),
                    }

    _defaults = {
       'company_id': lambda s, cr, uid, c: s.pool.get('res.company').\
                     _company_default_get(cr, uid, 'df.payment.request.type',
                                                                    context=c),
        'emission_date': fields.date.context_today,
        'reception_date': fields.date.context_today,
        'state': 'draft',
        'status_bar': lambda self, cr, uid, context: 'draft',
        'dummy': False,
        'payment_order_number': _("No code"),
        'is_debit': _get_nature,
        'provenance': 'treasury',
        'type_doc': 'check'
        }

#    def _auto_init(self, cr, context=None):
#        super(df_payment_order, self)._auto_init(cr, context)
#        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
#        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'df_payment_order_name_model_uid_unique_index'")
#        if not cr.fetchone():
#            cr.execute('CREATE UNIQUE INDEX "df_payment_order_name_model_uid_unique_index" ON df_payment_order (lower(name),company_id)')

    def _check_reception_date(self, cr, uid, ids, context=None):
        """This function _check_reception_date: Check that the reception date
        not be bigger than the emission date.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        for obj in self.browse(cr, uid, ids, context=context):
            reception_date = obj.reception_date
            emission_date = obj.emission_date
            if emission_date > reception_date:
                return False
        return True

    def _check_details_line(self, cr, uid, ids, context=None):
        """This function _check_details_line: Check that the order have at
        least a detail line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        var = len(self.browse(cr, uid, ids[0],
                              context=context).detail_lines_ids)
        if var == 0:
            return False
        return True

    def _check_company_bank_account(self, cr, uid, ids, context=None):
        """This function _check_company_bank_account: Check that the currency
        of the request type is equal that the currency of the company bank
        account.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.bank_account_id:
            pool_request_type = self.pool.get('df.payment.request.type')
            obj_bank_account = self.pool.get('res.partner.bank').browse(cr,
                                                uid, obj.bank_account_id.id,
                                                context=context)
            if obj.payment_request_type_id:
                currency_type_id = pool_request_type.browse(cr, uid,
                                    obj.payment_request_type_id.id). \
                                                            currency_id.id
                currency_account_id = obj_bank_account.currency.id
                if currency_type_id != currency_account_id:
                    return False
            if obj_bank_account.close_account == True:
                return False
        return True

    def _check_reference_payment_order(self, cr, uid, ids, context=None):
        """This function _check_reference_payment_order: Check that the
        currency of the reference payment order is distinct than the currency
        of the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        ref_payment_order_id = self.browse(cr, uid, ids[0], context=context). \
                                                payment_order_id.id
        if ref_payment_order_id:
            currency_type_id = self.pool.get('df.payment.request.type').\
            browse(cr, uid, self.browse(cr, uid, ids[0], context=context).\
                                    payment_request_type_id.id).currency_id.id
            currency_ref_type_id = self.pool.get('df.payment.request.type'). \
                     browse(cr, uid, self.browse(cr, uid,
                            ref_payment_order_id).payment_request_type_id.id).\
                                    currency_id.id
            if currency_type_id == currency_ref_type_id:
                return False
        return True

    def _check_partner(self, cr, uid, ids, context=None):
        """This function _check_partner: Check that the partner is correct.
        The partner depends of the provenance and nature of the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        partner_id = False
        if obj.partner_id:
            partner_id = obj.partner_id.id
        if partner_id:
            if obj.provenance in ['cash', 'payroll']:
                return self.pool.get('res.partner').\
                                  browse(cr, uid, partner_id, context).employee
            elif obj.provenance == 'treasury':
                if obj.is_debit:
                    return self.pool.get('res.partner').\
                      browse(cr, uid, partner_id, context).employee or \
                          self.pool.get('res.partner').\
                              browse(cr, uid, partner_id, context).supplier
                else:
                    return self.pool.get('res.partner').\
                      browse(cr, uid, partner_id, context).customer
            elif obj.provenance == 'distribution':
                return True
            else:
                if obj.is_debit:
                    return self.pool.get('res.partner').\
                      browse(cr, uid, partner_id, context).supplier
                else:
                    return self.pool.get('res.partner').\
                      browse(cr, uid, partner_id, context).customer
        return True

    #Las cuenta bancaria del proveedor debe pertenecer efectivamente al
    #proveedor seleccionado.

    def _check_partner_bank_account(self, cr, uid, ids, context=None):
        """This function _check_partner_bank_account: Check that the partner
        of the bank account is equal than the selected partner.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        partner_id = False
        if obj.partner_id:
            partner_id = obj.partner_id.id
        partner_bank_account_id = obj.partner_bank_account_id.id
        if partner_id and partner_bank_account_id:
            return self.pool.get('res.partner.bank'). \
                browse(cr, uid, partner_bank_account_id, context=context). \
                        partner_id.id == partner_id
        return True

    _constraints = [
                    (_check_reception_date,
                      "Error: The reception date can't less than "
                      "the emission date.",
                    ['reception_date']),
                    (_check_details_line,
                     "Error: Have to exist at least one valid detail line "
                     "in the payment order.",
                    ['detail_lines_ids']),
                    (_check_company_bank_account,
                     "Error: -The company bank account has to be in the "
                     "currency below to the payment order type. \r\n"
                     "-The company bank account cant be closed.",
                    ['bank_account_id']),
                    (_check_reference_payment_order,
                     "Error: The reference payment order has to be in "
                     "different currency that the current payment order",
                    ['payment_order_id']),
                    (_check_partner,
                     "Error: The provider is not correct. Verify that the "
                     "selected vendor is provider type if the selected "
                     "provenance is Purchase, otherwise the provider must "
                     "be of type employee.",
                    ['partner_id']),
                    (_check_partner_bank_account,
                     "Error: The partner bank account selected don´t below "
                     "to the partner selected.",
                     ['partner_bank_account_id']),
                    ]

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: Validate the states we can unlink the
        orders.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids to be unlinked."""

        if context is None:
            context = {}
        unlink_ids = []
        payment_ords = self.read(cr, uid, ids, ['state', 'is_debit'],
                                 context=context)
        if type(payment_ords) == type([]):
            for payment_ord in payment_ords:
                if payment_ord['is_debit'] == True:
                    #if payment_ord['state'] in ('open') or \
                    if payment_ord['state'] in ('draft'):
                        unlink_ids.append(payment_ord['id'])
                elif payment_ord['state'] in ('draft'):
                    unlink_ids.append(payment_ord['id'])
                else:
                    raise osv.except_osv(_("Invalid action!"),
                    _("You can not delete the payment order in this state."))
        elif type(payment_ords) == type({}):
            if payment_ords['is_debit'] == True:
                if 'open' in payment_ords['state'] or \
                                            'draft' in payment_ords['state']:
                    unlink_ids.append(payment_ords['id'])
            elif 'draft' in payment_ords['state']:
                unlink_ids.append(payment_ords['id'])
            else:
                raise osv.except_osv(_("Invalid action!"),
                    _("You can not delete the payment order in this state."))
        return super(df_payment_order, self).unlink(cr, uid, unlink_ids,
                                                       context)

    def write(self, cr, uid, ids, vals, context):
        """This function write: Put the payment_order_id in VALS if is not
        in VALS.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param values: A dictionary that contents the fields was modified,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of fields to be modified."""

        if context is None:
            context = {}
        if isinstance(ids, int) or isinstance(ids, long):
            ids = [ids]
        if 'payment_order_id' in vals:
            if vals['payment_order_id'] != False:
                idss = self.search(cr, uid,
                                   [('payment_order_id', '=', ids[0])])
                if idss:
                    obj = self.browse(cr, uid, idss[0], context)
                    if obj.payment_order_id != False:
                        if not 'stop1' in context:
                            context.update({'stop1': True})
                            obj.write({'payment_order_id': False})
                obj = self.browse(cr, uid, vals['payment_order_id'], context)
                if not obj.payment_order_id:
                    if not 'stop2' in context:
                        context.update({'stop2': True})
                        obj.write({'payment_order_id': ids[0]})
            else:
                idss = self.search(cr, uid,
                                   [('payment_order_id', '=', ids[0])])
                if idss:
                    obj = self.browse(cr, uid, idss[0], context)
                    if obj.payment_order_id != False:
                        if not 'stop3' in context:
                            context.update({'stop3': True})
                            obj.write({'payment_order_id': False})
        if not 'module' in context:
            if not 'dummy' in vals:
                vals['dummy'] = not self.browse(cr, uid, ids[0]).dummy
        return super(df_payment_order, self).write(cr, uid, ids, vals, context)

    def create(self, cr, uid, values, context=None):
        """This function create: Create status historical entry and put the
        value of the fields: pay_ord_currency and partner_company_id.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param values: A dictionary with the values of the new record,
        @param context: context arguments, like lang, time zone
        @return: Returns the id of the new record created."""

        if context is None:
            context = {}
        id_new = super(df_payment_order, self).\
                    create(cr, uid, values, context)
        obj = self.browse(cr, uid, id_new, context=context)
        if 'nature' in context:
            if context.get('nature') == 'credit':
                self._create_status_history(cr, uid, id_new, 'draft', context)
        if obj.payment_request_type_id:
            pay_ord_currency = obj.payment_request_type_id.currency_id.id
            obj.write({'pay_ord_currency': pay_ord_currency}, context=context)
        if obj.company_id:
            partner_company_id = obj.company_id.partner_id.id
            obj.write({'partner_company_id': partner_company_id},
                      context=context)
        return id_new

    def fields_get(self, cr, uid, fields=None, context=None):
        """This function fields_get: Is use to set up the values of the
        modifiers readonly and invisible for the different states for each
        field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param fields: list of fields for default value,
        @param context: context arguments, like lang, time zone,
        @return: A dictionary which of fields with values."""

        res = super(df_payment_order, self).fields_get(cr, uid,
                                                 fields, context)
        if context is None:
            context = {}
        article = {
                      'draft': [('invisible', True)],
                      'open': [('invisible', False), ('readonly', True)],
                      'pending': [('invisible', False), ('readonly', True)],
                      'approved': [('invisible', False), ('readonly', True)],
                      'rejected': [('invisible', False), ('readonly', True)],
                      'paid': [('invisible', False), ('readonly', True)],
                      'received': [('invisible', False), ('readonly', True)],
                      'discarded': [('invisible', False), ('readonly', True)],
                  }
        article2 = {
                        'open': [('readonly', True)],
                        'pending': [('readonly', True)],
                        'approved': [('readonly', True)],
                        'rejected': [('readonly', True)],
                        'paid': [('readonly', True)],
                        'received': [('readonly', True)],
                        'discarded': [('readonly', True)],
                    }
        article3 = {
                        'open': [('readonly', True), ('required', True)],
                        'pending': [('readonly', True), ('required', True)],
                        'approved': [('readonly', True), ('required', True)],
                        'rejected': [('readonly', True), ('required', True)],
                        'paid': [('readonly', True), ('required', True)],
                        'received': [('readonly', True), ('required', True)],
                        'discarded': [('readonly', True), ('required', True)],
                    }
        article4 = {
                        'pending': [('readonly', True)],
                        'approved': [('readonly', True)],
                        'rejected': [('readonly', True)],
                        'paid': [('readonly', True)],
                        'received': [('readonly', True)],
                        'discarded': [('readonly', True)],
                    }
        article5 = {
                        'draft': [('readonly', True)],
                        'rejected': [('readonly', True)],
                        'discarded': [('readonly', True)],
                    }
        article6 = {
                        'approved': [('readonly', True)],
                        'rejected': [('readonly', True)],
                        'paid': [('readonly', True)],
                        'received': [('readonly', True)],
                        'discarded': [('readonly', True)],
                    }
        states = {
                        'payment_request_number': article,
                        'payment_order_number': article,
                        'payment_request_type_id': article2,
                        'emission_date': article2,
                        'reception_date': article6,
                        'partner_id': article2,
                        'bank_account_id': article4,
                        'partner_bank_account_id': article2,
                        'payment_order_id': article5,
                        'detail_lines_ids': article3,
                 }
        for field in res:
            if field in states.keys():
                for key, value in states[field].items():
                    res[field].setdefault('states', {})
                    res[field]['states'][key] = value
        return res

    def fields_view_get(self, cr, uid, view_id=None, view_type=None,
                         context=None, toolbar=False, submenu=False):
        """This function fields_view_get: Is used to configure the views in
        correspondence with the nature of the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param view_id: the id of the view loaded,
        @param view_type: the type of the view loaded,
        @param context: context arguments, like lang, time zone,
        @param toolbar: contains a list of reports, wizards, and links related
        to current model,
        @param submenu: Deprecated,
        @return: Returns architecture of the view."""

        res = super(df_payment_order, self).fields_view_get(cr, uid, view_id,
                                                view_type, context=context,
                                                    toolbar=toolbar,
                                                        submenu=submenu)
        if context is None:
            context = {}
        if 'nature' in context:
            doc = etree.XML(res['arch'])
            if context.get('nature') == 'debit':
                if view_type == 'tree' or view_type == 'search':
                    title = _('Payment orders')
                else:
                    title = _('Payment order')
            else:
                if view_type == 'tree' or view_type == 'search':
                    title = _('Recovery orders')
                else:
                    title = _('Recovery order')
            doc.attrib['string'] = title

            if view_type == 'search':
                if context['nature'] == 'credit':
                    list_state = [
                    ('draft', _('Request')),
                    ('open', _('Open')),
                    ('approved', _('Approved')),
                    ('discarded', _('Discarded')),
                    ('pend_reconciled', _('Pending reconciled')),
                    ('received', _('Received'))
                    ]
                elif context['nature'] == 'debit':
                    list_state = [
                    ('open', _('Open')),
                    ('pending', _('Pending')),
                    ('approved', _('Approved')),
                    ('rejected', _('Rejected')),
                    ('discarded', _('Discarded')),
                    ('paid', _('Paid')),
                    ]
                else:
                    list_state = []
                res['fields']['state']['selection'] = list_state
                res['arch'] = etree.tostring(doc)
        return res

    def _change_detail_lines_state(self, cr, uid, ids, state, context=None):
        """This function _change_detail_lines_state: Search all the orders
        details lines related with the order and change its states for the
        values of state parameter.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param state: the new state,
        @param context: context arguments, like lang, time zone
        @return: Returns None."""

        for ide in ids:
            idss = self.pool.get('df.payment.order.line'). \
                    search(cr, uid, [('payment_order_id', '=', ide)])
            for detail_line in self.pool.get('df.payment.order.line'). \
                    browse(cr, uid, idss):
                if detail_line.state != 'canceled' and \
                   detail_line.state != 'discarded':
                    detail_line.write({'state': state, 'status_bar': state},
                                                            context=context)

    def _setting_talonary_sequence(self, cr, uid, ids, context=None):
        """This function _setting_talonary_sequence: Return the generate code
        by the object df.finance.talonary.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a sequence number.
        @exceptions: It is not an active talonary asociate."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        payment_request_type_id = obj.payment_request_type_id.id
        if payment_request_type_id:
            talonary_id = self.pool.get('df.finance.talonary'). \
                search(cr, uid, [('active', '=', True),
                    ('payment_request_type_id', '=', payment_request_type_id)])
            if talonary_id:
                talonary_obj = self.pool.get('df.finance.talonary'). \
                browse(cr, uid, talonary_id[0])
                next_val = talonary_obj.next_by_id(talonary_id[0],
                                                           context)
                return next_val
            else:
                raise osv.except_osv(_("Error"), _("There is not an active "
                     "sequence by payment order type."))

    def _build_history(self, cr, uid, ids, state, context=None):
        """This function _build_history: Create an entry in the historical.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param state: the state to put in the historical,
        @param context: context arguments, like lang, time zone
        @return: Returns a new historical entry id."""

        historic_record = {}
        login_user = self.pool.get('res.users').browse(cr, uid, uid).name
        historic_record['user_name'] = login_user
        historic_record['payment_ord_id'] = ids[0]
        historic_record['state_key'] = state
        obj_state_historic = self.pool.get('df.finance.state.historic')
        return obj_state_historic.create(cr, uid, historic_record)

    def _create_status_history(self, cr, uid, ids, state, context=None):
        """This function _create_status_history: Create a registry of the state
        in the status history.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param state: the state to put in the historical,
        @param context: context arguments, like lang, time zone
        @return: Returns a call to method: _build_history ."""

        if context is None:
            context = {}
        if isinstance(ids, int) or isinstance(ids, long):
            ids = [ids]
        idss = self.pool.get('df.finance.state.historic'). \
                search(cr, uid, [('payment_ord_id', '=', ids[0])])
        if idss:
            if self.pool.get('df.finance.state.historic'). \
                browse(cr, uid, idss[len(idss) - 1]).state_key != state:
                return self._build_history(cr, uid, ids, state, context)
        else:
            return self._build_history(cr, uid, ids, state, context)

    def payment_order_open(self, cr, uid, ids, context=None):
        """This function payment_order_open: Is execute when the order change
        to OPEN state. The value of the solicited_amount is establish.
        All the details lines related with the order pass to this state and
        the state is register in the historical of states.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._change_detail_lines_state(cr, uid, ids, 'open', context)
        obj = self.browse(cr, uid, ids[0], context=context)
        code = _("No code")
        if obj.payment_request_type_id and obj.bank_account_id and \
                                                obj.partner_id:
            if obj.state == 'draft':
                if obj.payment_request_type_id:
                    code = self._setting_talonary_sequence(cr, uid, ids,
                                                        context=context)
                obj.write({'solicited_amount': obj.amount}, context=context)
                idss = self.pool.get('df.payment.order.line'). \
                    search(cr, uid, [('payment_order_id', '=', ids[0])])
                for detail_line in self.pool.get('df.payment.order.line'). \
                    browse(cr, uid, idss):
                    detail_line.write({'solicited_amount': detail_line.amount},
                                         context=context)
            else:
                code = obj.payment_order_number
            self._create_status_history(cr, uid, ids, 'open', context)
            self.write(cr, uid, ids,
                       {'state': 'open', 'status_bar': 'open',
                            'payment_order_number': code}, context)
            return True
        raise osv.except_osv(_('Error'),
                             _("You have to complete required fields."))

    def payment_order_pending(self, cr, uid, ids, context=None):
        """This function payment_order_pending: Is execute when the order
        change to PENDING state. When the emission date is bigger than today,
        the order can't pass to this state. All the details lines related with
        the order pass to this state and the state is register in the
        historical of states.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        today = datetime.strftime(datetime.today(), '%Y-%m-%d')
        if obj.emission_date > today:
            raise osv.except_osv(_('Error'), _('The order cant be '
                                               'pass to this state because '
                                               'the date has not arrived yet.')
                                 )
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._change_detail_lines_state(cr, uid, ids, 'pending', context)
        self._create_status_history(cr, uid, ids, 'pending', context)
        self.write(cr, uid, ids, {'state': 'pending',
                                   'status_bar': 'pending'}, context)
        if obj.state == 'rejected' and obj.payment_request_id:
            obj.payment_request_id.payment_request_pending(context=context)
            obj.payment_request_id.write({'pending': True},
                                                 context=context)
        return True

    def payment_order_approved(self, cr, uid, ids, context=None):
        """This function payment_order_approved: Is execute when the order
        change to APPROVED state. All the details lines related with the order
        pass to this state and the state is register in the historical
        of states.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        today = datetime.today().strftime('%Y-%m-%d')
        if obj.reception_date <= today:
            self._change_detail_lines_state(cr, uid, ids, 'approved', context)
            self._create_status_history(cr, uid, ids, 'approved', context)
            self.write(cr, uid, ids, {'state': 'approved',
                                      'status_bar': 'approved'}, context)
            if obj.payment_request_id:
                obj.payment_request_id. \
                    payment_request_approved(context=context)
            return True
        else:
            raise osv.except_osv(_('Error'),
                             _("You can not change an order with reception "
                               "date lower than today."))

    def payment_order_rejected(self, cr, uid, ids, context=None):
        """This function payment_order_rejected: Is execute when the order
        change to REJECTED state. All the details lines related with the order
        pass to this state and the state is register in the historical
        of states.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._change_detail_lines_state(cr, uid, ids, 'rejected', context)
        self._create_status_history(cr, uid, ids, 'rejected', context)
        po = self.browse(cr, uid, ids[0], context=context)
        po.write({'state': 'rejected', 'status_bar': 'rejected'},
                                                        context=context)
        if  po.payment_request_id.amount != po.amount:
            po.payment_request_id.write({'pending': False}, context=context)
        else:
            if po.payment_request_id:
                po.payment_request_id.payment_request_rejected(context=context)
        return True

    def payment_order_paid(self, cr, uid, ids, context=None):
        """This function payment_order_paid: Is execute when the order change
        to PAID state. The state is register in the historical of states.
        If the order is related with a request is execute
        payment_request_paid method.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._change_detail_lines_state(cr, uid, ids, 'paid', context)
        self._create_status_history(cr, uid, ids, 'paid', context)
        self.write(cr, uid, ids, {'state': 'paid',
                                  'status_bar': 'paid'}, context)
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.payment_request_id:
            obj.payment_request_id.payment_request_paid(context=context)
        return True

    def payment_order_received(self, cr, uid, ids, context=None):
        """This function payment_order_received: Is execute when the order
        change to RECEIVED state. The state is register in the historical of
        states.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._change_detail_lines_state(cr, uid, ids, 'received', context)
        self._create_status_history(cr, uid, ids, 'received', context)
        self.write(cr, uid, ids, {'state': 'received',
                                   'status_bar': 'received'}, context)
        return True

    def payment_order_discarded(self, cr, uid, ids, context=None):
        """This function payment_order_discarded: Is execute when the order
        change to DISCARDED state. The state is register in the historical of
        states. If the order is related with a request and the state of the
        request is PAID, the request will put in PENDING state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        for pay_ord in self.browse(cr, uid, ids, context=context):
            if pay_ord.payment_request_id and pay_ord. \
                payment_request_id.state in ['paid']:
                pay_ord.payment_request_id. \
                            _create_status_history('pending',
                                                         context=context)
                pay_ord.payment_request_id.write({'state': 'pending',
                                                'status_bar': 'pending'},
                                                          context=context)
        self._create_status_history(cr, uid, ids, 'discarded', context)
        self.write(cr, uid, ids, {'state': 'discarded',
                                   'status_bar': 'discarded',
                                   'payment_request_id': False}, context)
        return True

    def payment_order_pend_reconciled(self, cr, uid, ids, context=None):
        """This function payment_order_pend_reconciled: Is execute when the
        order change to PEND_RECONCILED state the state is register in
        the historical of states.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._create_status_history(cr, uid, ids, 'pend_reconciled', context)
        self.write(cr, uid, ids, {'state': 'pend_reconciled',
                                   'status_bar': 'pend_reconciled'}, context)
        return True

df_payment_order()


class df_payment_order_line(osv.osv):
    """
    This class manage the details lines of an order.
    reference: type char, Character string that references the detail
                         line of the bill.
    nature: type char
    is_debit: type boolean
    financial_id: type many2one, Financial indicator associated with the
                                 order detail line.
    account_analytic_id: type many2one, Analytical account associated with the
                                     order detail line.
    payment_order_id: type many2one,
    payment_request_line_id: type many2one
    provenance: type related(char)
    solicited_amount: type float
    amount: type float, Total amount of order detail line.
    pending_amount: type function(float)
    used_in_paid: type boolean
    state: type selection
    status_bar: type selection
    hide_btn_paid: type function(boolean)
    hide_btn_received: type function(boolean)
    move_line1_id: type many2one
    move_line2_id: type many2one
    reconciled_move_id: type many2one
    reconciled: type boolean
    residual: type function(float),
    type_doc: type related(char)
    _check_amount: The detail line amount has to be bigger than cero and less
                    than solicited amount.
    _check_unique: The indicator must be unique by order, analytic
                     account and reference
    """

    _name = 'df.payment.order.line'
    _rec_name = 'reference'

    def _pending_amount_compute(self, cr, uid, ids, field_name, args,
                                                            context=None):
        """This function _pending_amount_compute: Return the difference between
        the solicited amount an the amount.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        result = {}
        for line in self.browse(cr, uid, ids, context=context):
            if line.solicited_amount > 0:
                result[line.id] = line.solicited_amount - line.amount
            else:
                result[line.id] = 0.00
        return result

    def _get_nature(self, cr, uid, context=None):
        """This function _get_nature: Return the nature of the line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns True if nature is debit else False."""

        if context == None:
            context = {}
        if 'nature' in context:
            return context.get('nature') == 'debit'
        return False

    def onchange_amount(self, cr, uid, ids, amount, context=None):
        """This function onchange_amount: Check the amount; it has to be bigger
        than zero.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns None.
        @exception: if amount less or equal than cero."""

        if amount <= 0:
            raise osv.except_osv(_("Error"), _("The detail line amount has "
                "to be bigger than cero."))

    def onchange_status(self, cr, uid, ids, state, context=None):
        """This function onchange_status: Put the value of the field STATE to
        the value of the state parameter.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param state: the state value,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the values fields
        of the affected fields."""

        return {'value': {'state': state}}

    def _status_bar(self, cr, user, context=None):
        """This function _status_bar: Return the values will appear in the
        status bar. This values depends of the nature of the line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current users ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a list with the states."""

        if context is None:
            context = {}
        res = []
        if 'nature' in context:
            if context. get('nature') == 'credit':
                res.insert(len(res), ('draft', _('Request')))
                res.insert(len(res), ('open', _('Open')))
                res.insert(len(res), ('approved', _('Approved')))
                res.insert(len(res), ('canceled', _('Canceled')))
                res.insert(len(res), ('discarded', _('Discarded')))
                res.insert(len(res), ('pend_reconciled',
                                                _('Pending reconciled')))
                res.insert(len(res), ('received', _('Received')))
            else:
                res.insert(len(res), ('open', _('Open')))
                res.insert(len(res), ('pending', _('Pending')))
                res.insert(len(res), ('approved', _('Approved')))
                res.insert(len(res), ('rejected', _('Rejected')))
                res.insert(len(res), ('canceled', _('Canceled')))
                res.insert(len(res), ('discarded', _('Discarded')))
                res.insert(len(res), ('paid', _('Paid')))
        return res

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        """This function _hidden_button_form: Determine the change state
        buttons will shows. The buttons will shows depends of the nature of the
        line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        res = {}
        values = {'hide_btn_paid': True, 'hide_btn_received': True}
        documents = self.browse(cr, uid, ids)
        for document in documents:
            if 'nature' in context:
                states = values.copy()
                state_from = document.state
                if context.get('nature') == 'credit':
                    if state_from == 'approved':
                        states['hide_btn_received'] = False
                else:
                    if state_from == 'approved':
                        states['hide_btn_paid'] = False
                res[document.id] = states
        return res

    def _set_residual(self, cr, uid, ids, field_name, args, context=None):
        """This function _set_residual: Return the Residual amount of the
        orders that come from invoicing.The residual amount calculates original
        amount of the order itself - paid amount
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        value = 0.0
        for line in self.browse(cr, uid, ids, context=context):
            if not line.reconciled_move_id:
                if line.move_line2_id:
                    if line.move_line1_id:
                        if line.residual > 0.00:
                            value = line.residual
                        else:
                            value = line.move_line1_id.debit or\
                                    line.move_line1_id.credit
                        value = (value - line.move_line2_id.debit) if \
                            line.move_line2_id.debit != 0 else \
                                (value - line.move_line2_id.credit)
                else:
                    if line.move_line1_id:
                        current_currency = line.payment_order_id. \
                                    partner_bank_account_id.currency.id
                        company_currency = line.payment_order_id. \
                                            bank_account_id.journal_id. \
                                                    company_id.currency_id.id
                        if current_currency != company_currency:
                            date = line.move_line1_id.move_id.date
                            #value = line.move_line1_id.debit or \
                                            #line.move_line1_id.credit
                            value = self.pool.get('df.finance.document'). \
                                        _convert_amount(cr, uid,
                                        current_currency, company_currency,
                                     line.amount, date, context=context)
            res[line.id] = value
        return res

    def _order2lines(self, cr, uid, ids, context=None):
        """This function _order2lines: Returns the ids of the lines associated
        with the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the keys that change."""

        lines = []
        for line in self.pool.get('df.payment.order'). \
                            browse(cr, uid, ids[0], context).detail_lines_ids:
            lines.append(line.id)
        return lines

    def _order_line_change(self, cr, uid, ids, context=None):
        """This function _order_line_change: Returns the ids of the lines.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids."""

        if context is None:
            context = {}
        return ids

    _columns = {
                'reference':
                    fields.char('Reference', size=64, required=True,
                    help="Character string that references the detail "
                         "line of the bill."),
                'nature':
                    fields.char('Nature', size=64, store=False),
                'is_debit':
                    fields.boolean('Is debit'),
                'financial_id':
                    fields.many2one('df.indicator', 'Financial indicator',
                    domain="['&','&',('type', '=', 'normal'),('outcome', '=', is_debit),('income', '=', not is_debit)]",
                    required=True,
                    help="Financial indicator associated with the "
                         "order detail line."),
                'account_analytic_id':
                    fields.many2one('account.analytic.account',
                                    'Analytic account',
                    help="Analytical account associated with the "
                         "order detail line."),
                'payment_order_id':
                    fields.many2one('df.payment.order', 'Payment order',
                                    required=True, ondelete='cascade'),
                'payment_request_line_id':
                    fields.many2one('df.payment.request.line',
                                    'Payment request'),
                'provenance':
                    fields.related('payment_order_id', 'provenance',
                           type='char', string='provenance', invisible=True),
                'solicited_amount':
                    fields.float('Amount solicited'),
                'amount':
                    fields.float('Amount', required=True,
                    help="Total amount of order detail line."),
                'pending_amount':
                    fields.function(_pending_amount_compute,
                                    string='Pending amount', type='float',
                                    method=True,
                                    help="Total pending amount due.",
                                    store={
                                           'df.payment.order.line':
                                            (lambda s, c, u, i, ctx=None: i,
                                            ['amount', 'solicited_amount'],
                                            20),
                                           }),
                'used_in_paid':
                    fields.boolean('Used in some paid', store=False,
                                   invisible=True),
                'state':
                    fields.selection([
                                        ('draft', 'Request'),
                                        ('open', 'Open'),
                                        ('pending', 'Pending'),
                                        ('approved', 'Approved'),
                                        ('rejected', 'Rejected'),
                                        ('canceled', 'Canceled'),
                                        ('discarded', 'Discarded'),
                                        ('pend_reconciled',
                                                'Pending reconciled'),
                                        ('paid', 'Paid'),
                                        ('received', 'Received')
                                    ], 'State', select=True, readonly=True),
                'status_bar':
                    fields.selection(_status_bar, 'Status Bar'),
                'hide_btn_paid':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button paid', multi="show_btn_form"),
                'hide_btn_received':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button received', multi="show_btn_form"),
                'move_line1_id':
                        fields.many2one('account.move.line',
                                        'Account Move Line 1'),
                'move_line2_id':
                        fields.many2one('account.move.line',
                                        'Account Move Line 2'),
                'reconciled_move_id':
                        fields.many2one('account.move',
                                        'Reconciled Account Move'),
                'reconciled':
                        fields.boolean('Reconciled'),

                'residual': fields.function(_set_residual,
                                        method=True,
                                        string='Residual',
                                        type='float',
                                        store={
                                                 'df.payment.order':
                                                  (_order2lines,
                                                   ['payment_request_type_id'],
                                                    20),
                                                 'df.payment.order.line':
                                                  (_order_line_change,
                                                  ['move_line2_id',
                                                   'reconciled_move_id'], 50)
                                               },
                                        ),
                'type_doc': fields.related('payment_order_id', 'type_doc',
                                type='char', string='Document Type',
                           invisible=True),
                }

    _defaults = {
        'is_debit': _get_nature,
        'hide_btn_paid': True,
        'hide_btn_received': True,
        'state': 'draft',
        'status_bar': lambda self, cr, uid, context: 'draft',
        'reconciled': False,
        'used_in_paid': False,
        'nature': lambda self, cr, uid, context: \
                    'income' if 'nature' in context and \
                                context['nature'] == 'credit' else 'outcome',
        }

    def revert_move(self, cr, uid, ids, context=None):
        """This function revert_move: Revert the created accounting entry when
        there is a fluctuation in the exchange rate and the order is pending to
        reconcile and at a later time one pays or receive according to be his
        nature.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns None."""

        for line_id in ids:
            line_obj = self.browse(cr, uid, line_id, context=context)
            if line_obj.reconciled_move_id and line_obj.state in ['received']:
                new_move_obj = None
                move_obj = line_obj.reconciled_move_id
                move_line_1 = move_obj.line_id[0]
                move_line_2 = move_obj.line_id[1]
                move_line1_values = {
                              'move_id': new_move_obj,
                              'name': _("Revert reconciled account move line ") +
                                                     '1',
                              'account_id': move_line_1.account_id.id,
                              'partner_id': move_line_1.partner_id.id,
                              'debit': move_line_1.credit,
                              'credit': move_line_1.debit,
                              'indicator_id': move_line_1.indicator_id.id,
                              'analytic_account_id': move_line_1. \
                                    analytic_account_id.id if move_line_1. \
                                                analytic_account_id else None,
                            }
                move_line2_values = {
                              'move_id': new_move_obj,
                              'name': _("Revert reconciled account move line ") +
                                                     '2',
                              'account_id': move_line_2.account_id.id,
                              'partner_id': move_line_2.partner_id.id,
                              'debit': move_line_2.credit,
                              'credit': move_line_2.debit,
                              'indicator_id': move_line_2.indicator_id.id,
                              'analytic_account_id': move_line_2.\
                                    analytic_account_id.id if move_line_2.\
                                            analytic_account_id else None,
                            }
                move_values = {
                            'journal_id': move_obj.journal_id.id,
                            'period_id': move_obj.period_id.id,
                            'date': move_obj.date,
                            'narration': move_obj.narration,
                            'module': move_obj.module,
                            'name': move_obj.name,
                            'ref': move_obj.ref,
                            'state': 'draft',
                            'line_id': [(0, 0, move_line1_values),
                                        (0, 0, move_line2_values)],
                            }
                pool_account_move = self.pool.get('account.move')
                move_obj_id = pool_account_move.create(cr,
                                    uid, move_values, context=None)
                pool_account_move.button_validate(cr, uid, [move_obj_id],
                                                                    context)
                line_obj.write({'reconciled_move_id': None},
                                                        context=context)

    def show_update_detail_line_wizard(self, cr, uid, ids, context=None):
        """This function show_update_detail_line_wizard: Load the wizard which
        allow update the order line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a view."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        wiz = self.pool.get('df.update.payment.order.line'). \
                        browse(cr, uid, ids[0])
        obj = self.browse(cr, uid, ids[0], context)
        payment_order_id = obj.payment_order_id.id
        reference = obj.reference
        financial_id = obj.financial_id.id
        account_analytic_id = obj.account_analytic_id.id
        amount = obj.amount
        state = obj.state
        detail_line_id = obj.id
        is_debit = obj.pool.get('df.payment.order').read(cr, uid,
                                        payment_order_id, ['is_debit'])
        wiz_view = wiz.open_update_payment_order_line(payment_order_id,
                            detail_line_id, reference, financial_id,
                                account_analytic_id, amount, state, is_debit,
                                context=context)
        return wiz_view

    def show_reconciled_detail_line_wizard(self, cr, uid, ids, context=None):
        """This function show_reconciled_detail_line_wizard: Load the wizard
        which allow reconciled the detail line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a view."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        wiz = self.pool.get('df.reconciled.payment.order.line'). \
                        browse(cr, uid, ids[0])
        obj = self.browse(cr, uid, ids[0], context)
        detail_line_id = obj.id
        context['model'] = 'df.payment.order.line'
        wiz_view = wiz.open_reconciled_payment_order_line(detail_line_id,
                                context=context)
        return wiz_view

    def delete_payment_order_line(self, cr, uid, ids, context=None):
        """This function delete_payment_order_line: Delete the detail line
        while exist at least a line related with the order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a view."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context)
        payment_order_id = obj.payment_order_id.id
        lines_id = self.search(cr, uid,
                               [('payment_order_id', '=', payment_order_id)])
        if len(lines_id) > 1:
            self.unlink(cr, uid, ids[0], context=context)
            obj_po = self.pool.get('df.payment.order').browse(cr, uid,
                                                              payment_order_id)

            mod_obj = self.pool.get('ir.model.data')
            form_view_id = mod_obj._get_id(cr, uid, 'df_payment_order',
                                            'df_payment_order_form_view')
            form_view = mod_obj.read(cr, uid, form_view_id, ['res_id'])
            tree_view_id = mod_obj._get_id(cr, uid, 'df_payment_order',
                                            'df_payment_order_tree_view')
            tree_view = mod_obj.read(cr, uid, tree_view_id, ['res_id'])

            dummy_value = obj_po.dummy
            obj_po.write({'dummy': not dummy_value}, context)
            titulo = _("Order")
            if 'nature' in context:
                if context.get('nature') == 'debit':
                    titulo = _("Payment Order")
                else:
                    titulo = _("Recovery Order")
            return {
                'name': titulo,
                'view_mode': 'tree,form',
                'view_id': False,
                'view_type': 'form',
                'res_model': 'df.payment.order',
                'res_id': payment_order_id,
                'type': 'ir.actions.act_window',
                'views': [(form_view['res_id'], 'form'),
                          (tree_view['res_id'], 'tree')],
                'nodestroy': True,
                'context': context}
        else:
            raise osv.except_osv(_("Error"), _("Have to exist at least one "
                        "valid detail line in the payment order."))

    def _check_amount(self, cr, uid, ids, context=None):
        """This function _check_amount: Verify that the amount is > 0 and the
        amount is <= solicited amount and state in draft or open.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a True if pass the restrict else False."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        amount = obj.amount
        solicited_amount = obj.solicited_amount
        if obj.used_in_paid:
            return True
        if amount <= 0:
            return False
        if amount > solicited_amount and obj.state not in ['draft', 'open']:
            return False
        return True

    def _check_unique(self, cr, uid, ids, context=None):
        """This function _check_unique: Verify that not exist more than one
        line with the same financial id, reference and account analytic id.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a True if pass the restrict else False."""

        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0])
        indicator = obj.financial_id.id
        reference = obj.reference
        provenance = obj.payment_order_id.provenance
        lines_ids = self.search(cr, uid, [('payment_order_id', '=',
                                            obj.payment_order_id.id)])
        cont = 0
        for line in lines_ids:
            if not obj.account_analytic_id:
                if not (self.browse(cr, uid, line).account_analytic_id) and \
                self.browse(cr, uid, line).financial_id.id == indicator and \
                self.browse(cr, uid, line).reference == reference:
                    cont = cont + 1
            else:
                analitic_account = obj.account_analytic_id.id
                if self.browse(cr, uid, line).account_analytic_id.id ==  \
                                                        analitic_account and \
                self.browse(cr, uid, line).financial_id.id == indicator and \
                self.browse(cr, uid, line).reference == reference:
                    cont = cont + 1
        if cont > 1 and provenance == 'treasury':
            return False
        else:
            return True

    _constraints = [(_check_amount,
                      "Error: The detail line amount has to be bigger "
                      "than cero and less than solicited amount.",
                            ['amount']),
                    (_check_unique,
                     "The indicator must be unique by order, analytic "
                     "account and reference!",
                            ['financial_id'])]

    def fields_view_get(self, cr, uid, view_id=None, view_type=None,
                         context=None, toolbar=False, submenu=False):
        """This function fields_view_get: Configure the details lines views
        depending of the nature of the line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param view_id: the id of the view loaded,
        @param view_type: the type of the view loaded,
        @param context: context arguments, like lang, time zone,
        @param toolbar: contains a list of reports, wizards, and links related
        to current model,
        @param submenu: Deprecated,
        @return: Returns architecture of the view."""

        res = super(df_payment_order_line, self).fields_view_get(cr, uid,
                                                                 view_id,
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
                    res['fields']['amount']['string'] = _("Amount payable")
            else:
                title = _('Recovery order line')
                if 'amount' in res['fields']:
                    res['fields']['amount']['string'] = _("Amount receivable")
            doc.attrib['string'] = title
            res['arch'] = etree.tostring(doc)

        return res

    def _is_an_irreconciled_offer(self, cr, uid, ids, context=None):
        """This function _is_an_irreconciled_offer: Verify the account credit
        and account debit are irreconciled.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a True if residual bigger than cero else False."""

        line_obj = self.browse(cr, uid, ids[0], context=context)
        if line_obj.residual > 0:
            return True
        return False

    def payment_order_line_paid(self, cr, uid, ids, context=None):
        """This function payment_order_line_paid: Is execute when paid a
        details line. Is all lines related with the order are paid, canceled or
        discarded then the order is paid too.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        line_obj = self.browse(cr, uid, ids[0], context=context)
        if line_obj.pending_amount == 0 or 'manual_proc' in context:
            self.write(cr, uid, ids, {'state': 'paid',
                                        'status_bar': 'paid'},
                                                        context=context)
        else:
            self.write(cr, uid, ids, {'used_in_paid': True,
                                      'amount': line_obj.amount})
        paymen_order_id = line_obj.payment_order_id.id
        idss = self.search(cr, uid,
                      [('payment_order_id', '=', paymen_order_id)])
        cont = 0
        for payment_order_line in self.browse(cr, uid, idss):
            if payment_order_line.state == 'paid' or \
               payment_order_line.state == 'canceled' or \
               payment_order_line.state == 'discarded':
                cont += 1
        if len(idss) == cont:
            po_object = self.pool.get('df.payment.order').\
                            browse(cr, uid, paymen_order_id)
            po_object.payment_order_paid(context)
        if line_obj.payment_request_line_id:
            line_obj.payment_request_line_id.payment_request_line_paid(
                                                               context=context)
        return {'type': 'ir.actions.act_window_close'}

    def payment_order_line_received(self, cr, uid, ids, context=None):
        """This function payment_order_line_received: Is execute when received
        a details line. Is all lines related with the order are received,
        canceled or discarded then the order is received too.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self.revert_move(cr, uid, ids, context)
        line_obj = self.browse(cr, uid, ids[0], context=context)
        if line_obj.pending_amount == 0 or 'manual_proc' in context:
            #El codigo va aqui
            if self._is_an_irreconciled_offer(cr, uid, ids, context=context):
                self.write(cr, uid, ids, {'state': 'pend_reconciled',
                                        'status_bar': 'pend_reconciled'},
                                                        context=context)
            else:
                self.write(cr, uid, ids, {'state': 'received',
                                        'status_bar': 'received'},
                                                        context=context)
        else:
            self.write(cr, uid, ids, {'used_in_paid': True})
        paymen_order_id = line_obj.payment_order_id.id
        idss = self.search(cr, uid,
                      [('payment_order_id', '=', paymen_order_id)])
        cont = 0
        cont_pend_reconciled = 0
        for payment_order_line in self.browse(cr, uid, idss):
            if payment_order_line.state == 'received' or \
               payment_order_line.state == 'canceled' or \
               payment_order_line.state == 'discarded':
                cont += 1
            elif payment_order_line.state == 'pend_reconciled':
                cont_pend_reconciled += 1
        po_object = self.pool.get('df.payment.order').\
                            browse(cr, uid, paymen_order_id)
        if len(idss) == cont:
            po_object.payment_order_received(context)
        elif cont_pend_reconciled > 0 and po_object.state not in \
                                                    ['pend_reconciled']:
            po_object.payment_order_pend_reconciled(context)

    def payment_order_line_cancel(self, cr, uid, ids, context=None):
        """This function payment_order_line_cancel: Is execute when canceled a
        details line. Is all lines related with the order are canceled or
        discarded then the order is canceled too.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self.revert_move(cr, uid, ids, context)
        for po_line in self.browse(cr, uid, ids, context=context):
            if po_line.payment_request_line_id and \
                po_line.payment_request_line_id.state in ['paid']:
                if po_line.payment_request_line_id.payment_request_id. \
                    amount == po_line.payment_order_id.amount:
                    po_line.payment_request_line_id.write({'state': 'approved',
                                            'status_bar': 'approved'})
                else:
                    po_line.payment_request_line_id.write({'state': 'pending',
                                            'status_bar': 'pending'})
        line_obj = self.browse(cr, uid, ids[0], context=context)
        if line_obj.pending_amount == 0 or 'manual_proc' in context:
            self.write(cr, uid, ids, {'state': 'canceled',
                                      'status_bar': 'canceled',
                                      'payment_request_line_id': False},
                                        context=context)
        else:
            self.write(cr, uid, ids, {'used_in_paid': True})
        paymen_order_id = self.browse(cr, uid, ids[0]).payment_order_id.id
        idss = self.search(cr, uid,
                      [('payment_order_id', '=', paymen_order_id)])
        cont = 0
        havePaid = False
        for payment_order_line in self.browse(cr, uid, idss):
            if payment_order_line.state == 'canceled' or \
               payment_order_line.state == 'discarded':
                cont += 1
            elif payment_order_line.state == 'paid':
                cont += 1
                havePaid = True
        if len(idss) == cont:
            po_object = self.pool.get('df.payment.order').\
                                browse(cr, uid, paymen_order_id)
            if havePaid == False:
                po_object.payment_order_discarded(context)
            else:
                po_object.payment_order_paid(context)

    def payment_order_line_discarded(self, cr, uid, ids, context=None):
        """This function payment_order_line_discarded: Is execute when
        discarded a details line. Is all lines related with the order are
        canceled or discarded then the order is canceled.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self.revert_move(cr, uid, ids, context)
        for po_line in self.browse(cr, uid, ids, context=context):
            if po_line.payment_request_line_id and \
                po_line.payment_request_line_id in ['paid']:
                if po_line.payment_request_line_id.payment_request_id. \
                    amount == po_line.payment_order_id.amount:
                    po_line.payment_request_line_id.write({'state': 'approved',
                                            'status_bar': 'approved'})
                else:
                    po_line.payment_request_line_id.write({'state': 'pending',
                                            'status_bar': 'pending'})
        line_obj = self.browse(cr, uid, ids[0], context=context)
        if line_obj.pending_amount == 0 or 'manual_proc' in context:
            self.write(cr, uid, ids, {'state': 'discarded',
                                      'status_bar': 'discarded',
                                      'payment_request_line': False},
                                                            context=context)
        else:
            self.write(cr, uid, ids, {'used_in_paid': True})
        paymen_order_id = self.browse(cr, uid, ids[0]).payment_order_id.id
        idss = self.search(cr, uid,
                      [('payment_order_id', '=', paymen_order_id)])
        cont = 0
        havePaid = False
        for payment_order_line in self.browse(cr, uid, idss):
            if payment_order_line.state == 'canceled' or \
               payment_order_line.state == 'discarded':
                cont += 1
            elif payment_order_line.state == 'paid':
                cont += 1
                havePaid = True
        if len(idss) == cont:
            po_object = self.pool.get('df.payment.order').\
                            browse(cr, uid, paymen_order_id)
            if havePaid == False:
                po_object.payment_order_discarded(context)
            else:
                po_object.payment_order_paid(context)

df_payment_order_line()


class payment_order_company(osv.osv):
    """
    This class extend from res.company class and include two fields used for
    configuration activities proposal."""

    _inherit = "res.company"

    _columns = {
        'income_currency_exchange_account_id': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Income Currency Rate",
            view_load=True,
             domain="[('type', '=', 'income')]",
            ),

        'expense_currency_exchange_account_id': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Expense Currency Rate",
            view_load=True,
             domain="[('type', '=', 'expense')]",
            ),
    }

payment_order_company()
