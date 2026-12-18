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
from lxml import etree

add_amount_to_text_function('es', amount_to_text_es)
amount_to_text_en._translate_funcs.update({'es': amount_to_text_es})
add_amount_to_text_function('en', amount_to_text_enx)
amount_to_text_en._translate_funcs.update({'en': amount_to_text_enx})


class df_payment_request(osv.osv):
    """This class manage payments request than are utilized to do
    payments."""

    _name = 'df.payment.request'
    _rec_name = 'name'
    _order = "reception_date asc"

    def _name_fnc(self, cr, uid, ids, field_name, args, context=None):
        """Returns the name of the order in the follow structure:
        Number - Payment request number - Parter name, in case that there is
        not a partner show the follow structure: Number -
        Payment request number."""

        result = {}
        name = " "
        for payment_ in self.browse(cr, uid, ids, context=context):
            if payment_.payment_request_type_id:
                name = payment_.payment_request_type_id.short_description
            if payment_.partner_id:
                name = name + ' - ' + payment_.payment_request_number \
                    + ' - ' + payment_.partner_id.name
            else:
                name = name + ' - ' + payment_.payment_request_number
            result[payment_.id] = name
        return result

    def _payed_amount_compute(self, cr, uid, ids, field_name, args,
                                                            context=None):
        """Return the sum of the difference between the solicited amount
        and the pending amount of the details lines paid or received."""

        result = {}
        for payment_ in self.browse(cr, uid, ids, context=context):
            total_amount = 0.00
            if payment_.detail_lines_ids:
                for line in payment_.detail_lines_ids:
                    if line.state == 'paid' or line.used_in_paid:
                        if line.amount == 0.00:
                            total_amount += \
                                line.solicited_amount - line.pending_amount
                        else:
                            total_amount += line.amount
            result[payment_.id] = total_amount
        return result

    def _pending_amount_compute(self, cr, uid, ids, field_name, args,
                                                            context=None):
        """Return the difference between the solicited amount and the
         sum of the pending amount of the details lines."""

        result = {}
        pending_amount = 0.00
        for payment_ in self.browse(cr, uid, ids, context=context):
            if payment_.detail_lines_ids:
                for line in payment_.detail_lines_ids:
                    if line.solicited_amount > 0.00 and \
                        line.solicited_amount != line.amount:
                        total = 0.00
                        for r_line in line.payment_order_line_ids:
                            total += r_line.amount
                        pending_amount += line.solicited_amount - total
            result[payment_.id] = pending_amount
        return result

    def _amount_compute(self, cr, uid, ids, field_name, args, context=None):
        """Return the total amount according to each line amount."""
        # languange in what the current user has the ui (user interface)
        # can be extracted from the context but we always not have context
        lang = ((self.pool.get('res.users').browse(cr, uid, uid,
                        context=context).context_lang).split('_')[0]).strip()
        result = {}
        # default values for the required documents
        # compute the amount and amount_letter according to his lines
        for payment_ in self.browse(cr, uid, ids, context=context):
            # if the document has line sum the amount of each
            total_amount = 0.00
            if payment_.detail_lines_ids:
                for line in payment_.detail_lines_ids:
                    if line.solicited_amount > 0.00:
                        total_amount += line.solicited_amount
                    else:
                        total_amount += line.amount
            # obtain the company currency or if present the
            #bank account currency for amount_letter calculation
            # the bank account currency is the same as
            #(related field) the bank account journal
            currency = payment_.company_id.currency_id
            if payment_.bank_account_id and \
                                payment_.bank_account_id.currency_id:
                currency = payment_.bank_account_id.currency_id
            letter_amount = amount_to_text(total_amount, lang, currency.symbol)
            result[payment_.id] = {'amount': total_amount,
                                   'letter_amount': letter_amount}
        return result

    def _pending_compute(self, cr, uid, ids, field_name, args, context=None):
        """Return True if exist at least one related payment order and the
        state is PENDING or APPROVED, in other case return False."""

        result = {}
        for payment_ in self.browse(cr, uid, ids, context=context):
            total = 0.00
            cont = 0
            result[payment_.id] = True
            if len(payment_.payment_order_ids):
                order_is_generate = False
                for payment_order_ in payment_.payment_order_ids:
                    if payment_order_.state not in ['draft', 'open']:
                        total += payment_order_.amount
                        if payment_order_.state in ['pending', 'approved']:
                            order_is_generate = True
                        elif payment_order_.state in ['rejected']:
                            cont += 1
                    else:
                        result[payment_.id] = True
                        return result
                if len(payment_.payment_order_ids) == cont and \
                    payment_.state not in ['rejected']:
                    result[payment_.id] = False
                elif payment_.amount > total and not order_is_generate:
                    result[payment_.id] = False
            elif payment_.state not in ['draft', 'open']:
                result[payment_.id] = False
        return result

    def onchange_check_emission_date(self, cr, uid, ids, emission_date,
                                     context=None):
        """Verify that the emmision date is not bigger than today."""

        if context is None:
            context = {}
        if emission_date:
            today = datetime.strftime(datetime.today(), '%Y-%m-%d')
            if emission_date > today:
                raise osv.except_osv(_('Error'), _("The emission date "
                                                   "can't bigger than today."))

    def onchange_check_reception_date(self, cr, uid, ids, emission_date,
                                             reception_date, context=None):
        """Verify that the reception date is not less than the emmision
         date."""

        if context is None:
            context = {}
        if reception_date and emission_date:
            if reception_date < emission_date:
                raise osv.except_osv(_('Error'), _("The reception date "
                                        "can't less than the emission date."))

    def onchange_company_id(self, cr, uid, ids, company_id, bank_account_id,
                            context=None):
        """Write the value of the field partner_company_id when change
         the field company_id."""

        if context is None:
            context = {}
        partner_id = self.pool.get('res.company'). \
                browse(cr, uid, company_id).partner_id.id
        return {'value': {'partner_company_id': partner_id}}

    def onchange_provenance(self, cr, uid, ids, provenance, context=None):
        """Determine the values that can be obtain by the field partner_id.
        This values depends of the provenance and nature of the request."""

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

    #Aplica cuando se elige o modifica el tipo de orden de pago.

    def onchange_payment_request_type_id(self, cr, uid, ids,
                                 partner_company_id, payment_request_type_id,
                                 partner_id, context=None):
        """Determine the values that can be obtain by the fields
        bank_account_id and partner_bank_account_id. This values depends of
        the selected request type."""

        res = {}
        if context is None:
            context = {}
        res['bank_account_id'] = None
        currency_id = self.pool.get('df.payment.request.type'). \
                        browse(cr, uid, payment_request_type_id).currency_id.id
        nature = self.pool.get('df.payment.request.type'). \
                        browse(cr, uid, payment_request_type_id).nature
        if nature != 'debit':
            res['payment_request_type_id'] = None
        res['pay_ord_currency'] = currency_id
        idss = self.pool.get('res.partner.bank').search(cr, uid,
                                    [('default_for_currency', '=', True),
                                     ('partner_id', '=', partner_company_id),
                                     ('currency', '=', currency_id),
                                     ('close_account', '=', False)], limit=1)
        if not idss:
            idss = self.pool.get('res.partner.bank').search(cr, uid,
                                    [('partner_id', '=', partner_company_id),
                                     ('currency', '=', currency_id),
                                     ('close_account', '=', False)], limit=1)
            if idss:
                res['bank_account_id'] = idss[0]
        else:
            res['bank_account_id'] = idss[0]

        if partner_id:
            res['partner_bank_account_id'] = None
            idss = self.pool.get('res.partner.bank').search(cr, uid,
                                    [('default_for_currency', '=', True),
                                     ('partner_id', '=', partner_id),
                                     ('close_account', '=', False)], limit=1)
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
        """Determine the values can be obtain by the fields partner_id and
         partner_bank_account_id. This values depends of the provenance,
         request type selected and nature."""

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
        """Verify all the amounts of the details lines. The amount of a
        detail line has to be bigger than zero."""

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
        """Return the nature of the order."""

        if context == None:
            context = {}
        if 'nature' in context:
            return context.get('nature') == 'debit'
        return False

    def _line2request(self, cr, uid, ids, context=None):
        """Return the payment request lines ids."""

        result = {}
        if self._name in ['df.payment.request.line']:
            pool_line = self.pool.get('df.payment.request.line')
            for request_line in pool_line.browse(cr, uid, ids,
                                                 context=context):
                if request_line.payment_request_id:
                    result[request_line.payment_request_id.id] = True
            return result.keys()
        return result

    def _status_bar(self, cr, user, context=None):
        """Return the values will appear in the status bar."""

        if context is None:
            context = {}
        res = [
                ('draft', _('Draft')),
                ('open', _('Request')),
                ('pending',  _('Pending')),
                ('approved',  _('Approved')),
                ('rejected',  _('Rejected')),
                ('discarded', _('Discarded')),
                ('pend_reconciled', _('Pending reconciled')),
                ('paid',  _('Paid')),
                ]
        return res

    _columns = {
                'name':
                    fields.function(_name_fnc,
                                    string='Name',
                                    type='char', method=True,
                                    help="Name of the payment request"
                                    " compose by type short description,"
                                    " code and partner.",
                                    store=True),
                'company_id':
                    fields.many2one('res.company', 'Company',
                                    required=True),
                'partner_company_id':
                    fields.integer('partner_company_id'),
                'payment_request_type_id':
                    fields.many2one('df.payment.request.type',
                                    'Payment request type',
                                    help="Type associated with the request."),
                'payment_request_number':
                    fields.char('Payment request number', size=64,
                                help="Identification number of the request."),
                'emission_date':
                    fields.date('Emission date', required=True,
                                help="Date it was issued the request."),
                'reception_date':
                    fields.date('Reception date', required=True,
                                help="Date it was received the request."),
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
                    fields.one2many('df.payment.request.line',
                                    'payment_request_id', 'Detail lines',
                                    required=True),
                'payment_order_ids':
                    fields.one2many('df.payment.order',
                                    'payment_request_id', 'Payment Orders'),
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
                                           'df.payment.request':
                                           (lambda s, c, u, i, ctx=None: i,
                                           ['amount', 'state',
                                              'detail_lines_ids',
                                              'dummy'], 20),
                                           'df.payment.request.line':
                                           (_line2request,
                                            ['amount', 'used_in_paid',
                                             'pending_amount', 'state'], 10),
                                           }),
                'pending_amount':
                     fields.function(_pending_amount_compute,
                                     string='Pending amount', priority=15,
                                     type='float', method=True,
                                     help="Total pending amount due.",
                                     store={
                                             'df.payment.request':
                                             (lambda s, c, u, i, ctx=None: i,
                                             ['amount', 'detail_lines_ids',
                                              'dummy', 'state'], 20),
                                             'df.payment.request.line':
                                             (_line2request,
                                              ['amount', 'used_in_paid',
                                               'pending_amount', 'state'], 10),
                                             }),
                'pending':
                     fields.function(_pending_compute,
                                     string='Pending amount', priority=15,
                                     type='boolean', method=True,
                                     store={
                                             'df.payment.request':
                                             (lambda s, c, u, i, ctx=None: i,
                                             ['amount', 'detail_lines_ids',
                                              'payment_order_ids',
                                              'dummy', 'state'], 20),
                                            'df.payment.request.line':
                                             (_line2request,
                                              ['amount', 'used_in_paid',
                                               'pending_amount', 'state'], 10),
                                             }),
                'dummy':
                    fields.boolean('dummy', invisible=True),
                'is_employee':
                    fields.boolean("Is employee", size=10),
                'is_debit':
                    fields.boolean('Is debit'),
                'pay_ord_currency':
                    fields.integer('pay_ord_currency'),
                'payment_request_type_currency':
                    fields.related('payment_request_type_id', 'currency_id',
                                   type='many2one', relation='res.currency',
                                   store=True,
                                   string='Payment request type currency'),
                'state_historic_ids':
                    fields.one2many('df.finance.state.historic',
                                    'payment_request_id',
                                    'State historic', readonly=True,
                                    ondelete='cascade'),
                'solicited_amount':
                    fields.float('Amount solicited'),
                'observations':
                    fields.text('Observations'),
                'provenance':
                    fields.selection([('treasury', _('Treasury'))],
                                     'Provenance', select=True, required=True,
                                     readonly=True,
                                     help="Module that comes the request."),
                'letter_amount':
                    fields.function(_amount_compute, string='Letter amount',
                                    type='text', size=255,
                                    multi='amount_compute', method=True,
                                    help="Total amount due in letter."),
                'payment_request_id':
                    fields.many2one('df.payment.request',
                                    'Reference payment request',
                                    states={'draft': [('invisible', False)]},
                                    help="Reference request"),
                'cant_payment_order_generated':
                    fields.integer('cant_payment_order_generated',
                                   invisible=True),
                'state':
                    fields.selection([
                                      ('draft', 'Draft'),
                                      ('open', 'Request'),
                                      ('pending', 'Pending'),
                                      ('approved', 'Approved'),
                                      ('rejected', 'Rejected'),
                                      ('discarded', 'Discarded'),
                                      ('pend_reconciled',
                                                'Pending reconciled'),
                                      ('paid', 'Paid'),
                                      ], 'State', select=True, readonly=True),
                'status_bar':
                    fields.selection(_status_bar, 'Status Bar'),
                'type_doc':
                    fields.char('Document type', size=64),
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
        'payment_request_number': _("No code"),
        'is_debit': _get_nature,
        'provenance': 'treasury',
        'pending': True,
        'cant_payment_order_generated': 0,
        'type_doc': 'check'
        }

    def _check_reception_date(self, cr, uid, ids, context=None):
        """Check that the reception date not be bigger than the
         emission date."""

        if context is None:
            context = {}
        for obj in self.browse(cr, uid, ids, context=context):
            reception_date = obj.reception_date
            emission_date = obj.emission_date
            if emission_date > reception_date:
                return False
        return True

    #No debe existir una orden de pago sin lineas de detalle.

    def _check_details_line(self, cr, uid, ids, context=None):
        """Check that the request have at least a detail line."""

        if context is None:
            context = {}
        var = len(self.browse(cr, uid, ids[0],
                              context=context).detail_lines_ids)
        if var == 0:
            return False
        return True

    def _check_company_bank_account(self, cr, uid, ids, context=None):
        """Check that the currency of the request type is equal that the
        currency of the company bank account."""

        if context is None:
            context = {}
        prt = self.pool.get('df.payment.request.type')
        obj = self.browse(cr, uid, ids[0], context=context)
        currency_type_id = False
        if obj.payment_request_type_id:
            currency_type_id = prt.browse(cr, uid,
                              obj.payment_request_type_id.id).currency_id.id
        if obj.bank_account_id:
            obj_bank_account = self.pool.get('res.partner.bank').browse(cr,
                                                uid, obj.bank_account_id.id)
            currency_account_id = obj_bank_account.currency.id
            if currency_type_id and currency_type_id != \
                currency_account_id or obj_bank_account.close_account == True:
                return False
        return True

    def _check_reference_payment_request(self, cr, uid, ids, context=None):
        """Check that the currency of the reference payment request
        is distinct than the currency of the request."""

        if context is None:
            context = {}
        ref_payment_request_id = self.browse(cr, uid, ids[0],
                                         context=context).payment_request_id.id
        if ref_payment_request_id:
            prt = self.pool.get('df.payment.request.type')
            obj = self.browse(cr, uid, ids[0], context=context)
            currency_type_id = False
            if obj.payment_request_type_id:
                currency_type_id = prt.browse(cr, uid,
                              obj.payment_request_type_id.id).currency_id.id
                currency_ref_type_id = prt.browse(cr, uid, self.browse(cr, uid,
                        ref_payment_request_id).payment_request_type_id.id).\
                                    currency_id.id
            if currency_type_id and currency_type_id == currency_ref_type_id:
                return False
        return True

    #Los proveedores deben estar definidos como tal.

    def _check_partner(self, cr, uid, ids, context=None):
        """Check that the partner is correct. The partner depends of
        the provenance and nature of the request."""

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
            else:
                if obj.is_debit:
                    return self.pool.get('res.partner').\
                      browse(cr, uid, partner_id, context).supplier
                else:
                    return self.pool.get('res.partner').\
                      browse(cr, uid, partner_id, context).customer
        return True

    def _check_partner_bank_account(self, cr, uid, ids, context=None):
        """Check that the partner of the bank account is equal than
        the selected partner."""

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
                     "in the payment request.",
                    ['detail_lines_ids']),
                    (_check_company_bank_account,
                     "Error: -The company bank account has to be in the "
                     "currency below to the payment request type. \r\n"
                      "-The company bank account cant be closed.",
                    ['bank_account_id']),
                    (_check_reference_payment_request,
                     "Error: The reference payment request has to be in "
                     "different currency that the current payment request.",
                    ['payment_request_id']),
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
        """Validate the states we can unlink the request."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        unlink_ids = []
        payment_ords = self.read(cr, uid, ids, ['state'], context=context)
        if type(payment_ords) == type([]):
            for payment_ord in payment_ords:
                if payment_ord['state'] in ('draft'):
                    unlink_ids.append(payment_ord['id'])
                else:
                    raise osv.except_osv(_("Invalid action!"),
                    _("You can not delete the payment request in this state."))
        elif type(payment_ords) == type({}):
            if 'draft' in payment_ords['state']:
                unlink_ids.append(payment_ords['id'])
            else:
                raise osv.except_osv(_("Invalid action!"),
                    _("You can not delete the payment request in this state."))
        return super(df_payment_request, self).unlink(cr, uid, unlink_ids,
                                                       context)

    def write(self, cr, uid, ids, vals, context):
        """Put the payment_request_id in VALS if is not in VALS."""

        if context is None:
            context = {}
        if isinstance(ids, int) or isinstance(ids, long):
            ids = [ids]
        if 'payment_request_id' in vals:
            if vals['payment_request_id'] != False:
                idss = self.search(cr, uid,
                                   [('payment_request_id', '=', ids[0])])
                if idss:
                    obj = self.browse(cr, uid, idss[0], context)
                    if obj.payment_request_id != False:
                        if not 'stop1' in context:
                            context.update({'stop1': True})
                            obj.write({'payment_request_id': False})
                obj = self.browse(cr, uid, vals['payment_request_id'], context)
                if not obj.payment_request_id:
                    if not 'stop2' in context:
                        context.update({'stop2': True})
                        obj.write({'payment_request_id': ids[0]})
            else:
                idss = self.search(cr, uid,
                                   [('payment_request_id', '=', ids[0])])
                if idss:
                    obj = self.browse(cr, uid, idss[0], context)
                    if obj.payment_request_id != False:
                        if not 'stop3' in context:
                            context.update({'stop3': True})
                            obj.write({'payment_request_id': False})
        if not 'module' in context:
            if not 'dummy' in vals:
                vals['dummy'] = not self.browse(cr, uid, ids[0]).dummy
        return super(df_payment_request, self).write(cr, uid, ids, vals,
                                                     context=context)

    def create(self, cr, uid, values, context=None):
        """Create status historical entry and put the value of the fields:
        pay_ord_currency and partner_company_id."""

        if context is None:
            context = {}
        id_new = super(df_payment_request, self).\
                    create(cr, uid, values, context)
        self._create_status_history(cr, uid, id_new, 'draft', context)
        obj = self.browse(cr, uid, id_new, context=context)
        if obj.payment_request_type_id:
            pay_ord_currency = obj.payment_request_type_id.currency_id.id
            obj.write({'pay_ord_currency': pay_ord_currency}, context=context)
        if obj.company_id:
            partner_company_id = obj.company_id.partner_id.id
            obj.write({'partner_company_id': partner_company_id},
                      context=context)
        return id_new

    #Se utiliza para habilitar o deshabilitar campos en dependencia del estado.

    def fields_get(self, cr, uid, fields=None, context=None):
        """Is use to set up the values of the modifiers readonly and
        invisible for the different states for each field."""

        if context is None:
            context = {}
        res = super(df_payment_request, self).fields_get(cr, uid,
                                                 fields, context)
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
        states = {
                       'payment_request_number': article,
                       'payment_request_type_id': article4,
                       'emission_date': article2,
                       'reception_date': article2,
                       'partner_id': article4,
                       'bank_account_id': article4,
#                       'provenance': article2,
                       'partner_bank_account_id': article4,
                       'payment_request_id': article5,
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
        """Is used to configure the views in correspondence with the
        nature of the order."""

        if context is None:
            context = {}
        res = super(df_payment_request, self).fields_view_get(cr, uid, view_id,
                                                view_type, context=context,
                                                    toolbar=toolbar,
                                                        submenu=submenu)
        doc = etree.XML(res['arch'])
        if view_type == 'tree' or view_type == 'search':
            if view_type == 'tree':
                node = doc.xpath("//field[@name='payed_amount']")[0]
                if len(node):
                    node = node[0]
                    node.set('string', _("Payed amount"))
            res['arch'] = etree.tostring(doc)
        return res

    def _setting_talonary_sequence(self, cr, uid, ids, context=None):
        """Return the generate code by the object df.finance.talonary."""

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
                     "sequence by payment request type."))

    def _build_history(self, cr, uid, ids, state, context=None):
        """Create an entry in the historical."""

        if context is None:
            context = {}
        historic_record = {}
        login_user = self.pool.get('res.users').browse(cr, uid, uid).name
        historic_record['user_name'] = login_user
        historic_record['payment_request_id'] = ids[0]
        historic_record['state_key'] = state
        obj_state_historic = self.pool.get('df.finance.state.historic')
        return obj_state_historic.create(cr, uid, historic_record)

    def _create_status_history(self, cr, uid, ids, state, context=None):
        """Create a registry of the state in the status history."""

        if context is None:
            context = {}
        if isinstance(ids, int) or isinstance(ids, long):
            ids = [ids]
        idss = self.pool.get('df.finance.state.historic'). \
                search(cr, uid, [('payment_request_id', '=', ids[0])])
        if idss:
            if self.pool.get('df.finance.state.historic'). \
                browse(cr, uid, idss[len(idss) - 1]).state_key != state:
                return self._build_history(cr, uid, ids, state, context)
        else:
            return self._build_history(cr, uid, ids, state, context)

    def _change_detail_lines_state(self, cr, uid, ids, state, context=None):
        """Search all the requests details lines related with the request
        and change its states for the values of state parameter."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        for ide in ids:
            idss = self.pool.get('df.payment.request.line'). \
                    search(cr, uid, [('payment_request_id', '=', ide)])
            for detail_line in self.pool.get('df.payment.request.line'). \
                    browse(cr, uid, idss):
                detail_line.write({'state': state, 'status_bar': state},
                                                            context=context)

    def payment_request_open(self, cr, uid, ids, context=None):
        """Is execute when the request change to OPEN state.
        The value of the solicited_amount is establish. All the details
        lines related with the request pass to this state and the state is
        register in the historical of states."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._change_detail_lines_state(cr, uid, ids, 'open', context)
        obj = self.browse(cr, uid, ids[0], context=context)
        code = _("No code")
        if obj.state == 'draft':
            if obj.payment_request_type_id:
                code = self._setting_talonary_sequence(cr, uid, ids,
                                                        context=context)
            obj.write({'solicited_amount': obj.amount}, context=context)
            idss = self.pool.get('df.payment.request.line'). \
                search(cr, uid, [('payment_request_id', '=', ids[0])])
            for detail_line in self.pool.get('df.payment.request.line'). \
                browse(cr, uid, idss):
                detail_line.write({'solicited_amount': detail_line.amount},
                                     context=context)
        else:
            code = obj.payment_request_number
        self._create_status_history(cr, uid, ids, 'open', context)
        self.write(cr, uid, ids,
                   {'state': 'open', 'status_bar': 'open',
                        'payment_request_number': code}, context)
        return True

    def payment_request_pending(self, cr, uid, ids, context=None):
        """Is execute when the request change to PENDING state.
        All the details lines related with the request pass to this state and
        the state is register in the historical of states."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.payment_request_type_id and obj.bank_account_id and \
                                                obj.partner_id:
            code = _("No code")
            if obj.payment_request_number == code:
                code = self._setting_talonary_sequence(cr, uid, ids,
                                                        context=context)
            else:
                code = obj.payment_request_number
            self._change_detail_lines_state(cr, uid, ids, 'pending', context)
            self._create_status_history(cr, uid, ids, 'pending', context)
            self.write(cr, uid, ids, {'payment_request_number': code,
                                      'state': 'pending',
                                      'status_bar': 'pending'}, context)
            return True
        raise osv.except_osv(_('Error'),
                             _("You have to complete required fields."))

    def payment_request_approved(self, cr, uid, ids, context=None):
        """Is execute when the request change to APPROVED state.
        All the details lines related with the request
        pass to this state and the state is register in the historical
        of states."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        today = datetime.today().strftime('%Y-%m-%d')
        if obj.reception_date <= today:
            total = 0.00
            for payment_order in obj.payment_order_ids:
                if payment_order.state in ['approved', 'paid', 'rejected',
                                           'discarded']:
                    total += payment_order.amount
            if obj.amount == total:
                self._change_detail_lines_state(cr, uid, ids, 'approved',
                                                                    context)
                self._create_status_history(cr, uid, ids, 'approved', context)
                self.write(cr, uid, ids, {'state': 'approved',
                                          'status_bar': 'approved'}, context)
            return True
        else:
            raise osv.except_osv(_('Error'),
                             _("You can not change a payment request with "
                               "reception date lower than today."))

    def payment_request_rejected(self, cr, uid, ids, context=None):
        """Is execute when the request change to REJECTED state.
        All the details lines related with the request
        pass to this state and the state is register in the historical
        of states."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        total = 0.00
        for payment_order in obj.payment_order_ids:
            if payment_order.state == 'rejected':
                total += payment_order.amount
        if obj.amount == total:
            self._change_detail_lines_state(cr, uid, ids, 'rejected', context)
            self._create_status_history(cr, uid, ids, 'rejected', context)
            self.write(cr, uid, ids, {'state': 'rejected',
                                      'status_bar': 'rejected'}, context)
        return True

    def payment_request_paid(self, cr, uid, ids, context=None):
        """Is execute when the request change to PAID state.
        the state is register in the historical of states."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        cont = 0
        for line in obj.detail_lines_ids:
            if line.state == 'paid':
                cont += 1
            else:
                total = 0.00
                for payment_order_line in line.payment_order_line_ids:
                    if payment_order_line.state in ['paid']:
                        total += payment_order_line.amount
                if line.solicited_amount == total:
                    line.write({'amount': total,
                                'pending_amount': 0.00}, context=context)
                    line.payment_request_line_paid(context=context)
                else:
                    solicited_amount = line.solicited_amount
                    line.write({'pending_amount': solicited_amount - total,
                                'amount': total,
                                'used_in_paid': True})
        if len(obj.detail_lines_ids) == cont:
            self._create_status_history(cr, uid, ids, 'paid', context)
            self.write(cr, uid, ids, {'state': 'paid',
                                      'status_bar': 'paid'}, context)
        return True

    def payment_request_discarded(self, cr, uid, ids, context=None):
        """Is execute when the request change to DISCARDED state.
        the state is register in the historical of states."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._create_status_history(cr, uid, ids, 'discarded', context)
        self.write(cr, uid, ids, {'state': 'discarded',
                                   'status_bar': 'discarded'}, context)
        return True

    def payment_request_pend_reconciled(self, cr, uid, ids, context=None):
        """Is execute when the request change to PEND_RECONCILED state.
        the state is register in the historical of states."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        self._create_status_history(cr, uid, ids, 'pend_reconciled', context)
        self.write(cr, uid, ids, {'state': 'pend_reconciled',
                                   'status_bar': 'pend_reconciled'}, context)
        return True

    def generate_payment_order(self, cr, uid, ids, context=None):
        """Generate a payment order with the datas of the request."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        all_data = self.read(cr, uid, ids, [], context=context)
        flag = False
        if all_data:
            all_data = all_data[0]
            if all_data['detail_lines_ids']:
                flag = True
                detail_lines_ids = \
                        [(0, 0, {
                                'reference': obj.reference,
                                'nature': 'debit',
                                'is_debit': True,
                                'financial_id': obj.financial_id.id,
                                'amount': obj.amount \
                                        if obj.pending_amount == 0.00 else \
                                        obj.pending_amount,
                                'solicited_amount': obj.amount \
                                        if obj.pending_amount == 0.00 else \
                                        obj.pending_amount,
                                'account_analytic_id': \
                                                    obj.account_analytic_id.id,
                                'payment_request_line_id': obj.id,
                                'state': 'open',
                                'status_bar': 'open',
                                'move_line1_id': obj.move_line1_id.id,
                                'reconciled': obj.reconciled,
                                }) for obj in self.pool.get('df.payment.request.line').browse(cr,
                                          uid, all_data['detail_lines_ids'],
                                          context=context) \
                                      if obj.state in ['pending', 'approved']]
            company_id = all_data['company_id'][0] \
                                if all_data['company_id'] else False
            payment_request_type_id = all_data['payment_request_type_id'][0] \
                            if all_data['payment_request_type_id'] else False
            partner_id = all_data['partner_id'][0] \
                                        if all_data['partner_id'] else False
            partner_bank_account_id = all_data['partner_bank_account_id'][0] \
                            if all_data['partner_bank_account_id'] else False
            bank_account_id = all_data['bank_account_id'][0] \
                                    if all_data['bank_account_id'] else False
            inc = all_data['cant_payment_order_generated'] + 1
            payment_order_number = all_data['payment_request_number'] + ' - ' + \
                    str(inc)
            vals = {'payment_request_id': all_data['id'],
                    'company_id': company_id,
                    'partner_company_id': all_data['partner_company_id'],
                    'payment_request_type_id': payment_request_type_id,
                    'payment_order_number': payment_order_number,
                    'payment_request_number':
                                        all_data['payment_request_number'],
                    'emission_date': all_data['emission_date'],
                    'reception_date': all_data['reception_date'],
                    'partner_id': partner_id,
                    'partner_bank_account_id': partner_bank_account_id,
                    'bank_account_id': bank_account_id,
                    'dummy': all_data['dummy'],
                    'is_employee': all_data['is_employee'],
                    'is_debit': all_data['is_debit'],
                    'pay_ord_currency': all_data['pay_ord_currency'],
                    'state': 'open',
                    'status_bar': 'open',
                    'observations': all_data['observations'],
                    'provenance': all_data['provenance'],
                    'type_doc': all_data['type_doc'],
                    'detail_lines_ids': detail_lines_ids if flag else False}
            payment_order_id = self.pool.get('df.payment.order').create(cr,
                                                    uid, vals, context=context)
            login_user = self.pool.get('res.users').browse(cr, uid, uid).name
            historic_records = [(0, 0, {'user_name': login_user,
                                        'payment_ord_id': payment_order_id,
                                        'state_key': 'open'})]
            self.pool.get('df.payment.order').write(cr, uid, payment_order_id,
                                    {'state_historic_ids': historic_records},
                                    context=context)
            self.write(cr, uid, ids, {'pending': True,
                                      'cant_payment_order_generated':
            all_data['cant_payment_order_generated'] + 1}, context=context)
        return True

df_payment_request()
