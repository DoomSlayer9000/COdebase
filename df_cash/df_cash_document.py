#-*- coding:utf-8 -*-
from osv import fields, osv
import decimal_precision as dp
import datetime
from lxml import etree
from osv import orm
from tools.translate import _
from tools.amount_to_text import *
from tools.amount_to_text_en import *
#from openerp.addons.df_finance.df_amount_to_text_es import *

from openerp.addons.df_finance.df_finance_document import df_finance_document
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP
#from threading import Semaphore
from openerp.addons.df_finance.df_finance_document import CASH_DOCUMENTS
from openerp.addons.df_finance.df_finance_document import FINANCIAL_DOCUMENTS
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_TYPES
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_NATURE
from openerp.addons.df_finance.df_finance_document import sync_lines_mutex

BUTTON_INVISIBLE_GROUP = {
                 'doc_pend_reimbursement': ['cash_income_receipt',
                                            'check_income_receipt',
                                            'reimbursement',
                                            'check_deposit',
                                            'cash_deposit',
                                            'advanced_traveler_payment',
                                            'advanced_petty_payment',
                          ],
                 'doc_pend_deposit': ['petty_payment_voucher',
                                      'reimbursement',
                                      'advanced_traveler_payment',
                                      'advanced_petty_payment',
                          ],
                 'doc_pend_confirm': ['petty_payment_voucher',
                                      'cash_income_receipt',
                                      'check_income_receipt',
                                      'check_deposit',
                                      'cash_deposit',
                                      'advanced_traveler_payment',
                                      'advanced_petty_payment',
                          ],
                 'doc_pend_liquidate': ['petty_payment_voucher',
                                        'cash_income_receipt',
                                        'check_income_receipt',
                                        'reimbursement',
                                        'check_deposit',
                                        'cash_deposit',
                          ],
                 'doc_reimbursement': ['cash_income_receipt',
                                      'check_income_receipt',
                                      'advanced_traveler_payment',
                                      'check_deposit',
                                      'cash_deposit',
                                      'advanced_petty_payment',
                                      'petty_payment_voucher',
                          ],
                 'doc_deposit': ['advanced_traveler_payment',
                                  'petty_payment_voucher',
                                  'advanced_petty_payment',
                                  'reimbursement',
                                  'cash_income_receipt',
                                  'check_income_receipt',
                          ],
                 'doc_return': ['cash_income_receipt',
                                  'check_income_receipt',
                                  'petty_payment_voucher',
                                  'check_deposit',
                                  'cash_deposit',
                                  'reimbursement',
                          ],
                 'doc_liquidate': ['cash_income_receipt',
                                  'check_income_receipt',
                                  'petty_payment_voucher',
                                  'check_deposit',
                                  'cash_deposit',
                                  'reimbursement',
                                  'advanced_petty_payment',
                          ],
                 }

DOCUMENT_WITH_LINES_MANUAL = [
                   'cash_income_receipt',
                   'advanced_traveler_payment',
                   'advanced_petty_payment',
]


class df_cash_document(osv.osv):
    _name = 'df.cash.document'
    _description = 'Cash Document'
    _inherits = {'df.finance.document': "document_id"}

    def name_get(self, cr, uid, ids, context=None):
        var = []
        if ids:
            doc = self.browse(cr, uid, ids, context)
            for d in doc:
                cat = self.pool.get('df.finance.document.category').browse(cr,
                                                   uid, d.type_id.id, context)
                if d.code:
                    if cat:
                        for i in range(len(DOCUMENT_TYPES)):
                            if DOCUMENT_TYPES[i][0] == cat.type_id.type:
                                doc_type = _(DOCUMENT_TYPES[i][1])
                                break
                        for i in range(len(DOCUMENT_NATURE)):
                            if DOCUMENT_NATURE[i][0] == cat.nature:
                                cat_nature = _(DOCUMENT_NATURE[i][1])
                                break
                        var.append((d.id, (d.code and \
                                (d.code + ' - ' + doc_type) or '') \
                                + ' - ' + cat_nature))
                else:
                    if cat:
                        for i in range(len(DOCUMENT_TYPES)):
                            if DOCUMENT_TYPES[i][0] == cat.type_id.type:
                                doc_type = _(DOCUMENT_TYPES[i][1])
                                break
                        for i in range(len(DOCUMENT_NATURE)):
                            if DOCUMENT_NATURE[i][0] == cat.nature:
                                cat_nature = _(DOCUMENT_NATURE[i][1])
                                break
                        var.append((d.id, (cat.name and \
                                (cat.name + ' - ' + doc_type) or '') \
                                + ' - ' + cat_nature))
        return var

    def onchange_test_due_date(self, cr, uid, ids, emission_date, due_date,
                               context=None):
        if emission_date and due_date:
            if emission_date > due_date:
                raise osv.except_osv(_('Error'), _('The due date cannot be '
                              'before the emission date.'))
        return

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        res = [
                ('draft', _('Draft')),
                ('cancelled', _('Cancelled'))
                ]
        return res

    def onchange_due_date(self, cr, uid, ids, emission_date, fund_type_id,
                                            context=None, cash_options=None,
                                                       finance_options=None):
        fd = self.pool.get('df.finance.document')
        finance_ids = []
        for finance_document in self.browse(cr, uid, ids, context=context):
            finance_ids.append(finance_document.document_id.id)
        result = fd.onchange_due_date(cr,
                                    uid,
                                    finance_ids,
                                    emission_date,
                                    context=context)
        options = self.onchange_fundtype(cr, uid, ids, fund_type_id,
                                               emission_date, context,
                                               cash_options, finance_options)
        if 'options' in options:
            result['options'] = options['options']
        return result

    def onchange_company_data(self, cr, uid, ids, company_id,
                              company_bank_account_id,
                              context=None):
        fd = self.pool.get('df.finance.document')
        finance_ids = []
        for finance_document in self.browse(cr, uid, ids, context=context):
            finance_ids.append(finance_document.document_id.id)
        return fd.onchange_company_data(
                                    cr,
                                    uid,
                                    finance_ids,
                                    company_id,
                                    company_bank_account_id,
                                    context=context)

#    def onchange_partner_data(self, cr, uid, ids, partner_id, company_id,
#                              context=None):
#        fd = self.pool.get('df.finance.document')
#        return fd.onchange_partner_data(
#                                    cr,
#                                    uid,
#                                    ids,
#                                    partner_id,
#                                    company_id,
#                                    context=context)

    def _check_details_lines(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in DOCUMENT_GROUP['cash']:
                if doc.type in DOCUMENT_WITH_LINES_MANUAL and \
                                                    doc.state == 'draft':
                    if len(doc.line_ids) == 0:
                        return False
                return True
            return True

    def _check_reference_reimbursement(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in DOCUMENT_GROUP['cash']:
                if doc.type == 'reimbursement' and \
                                                doc.state == 'draft':
                    if len(doc.payment_vouchers_ids) == 0:
                        return False
                return True
            return True

    def _check_reference_cash_deposit(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in DOCUMENT_GROUP['cash']:
                if doc.type == 'cash_deposit' and doc.state == 'draft' and\
                                                           not doc.fund_cancel:
                        if len(doc.cash_income_receipt_ids) == 0 and \
                                    doc.fund_type_id.fund_type != 'payroll':
                            return False
                return True
            return True

    def _check_reference_check_deposit(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in DOCUMENT_GROUP['cash']:
                if doc.type == 'check_deposit' and doc.state == 'draft':
                    if len(doc.check_income_receipt_ids) == 0:
                        return False
                return True
            return True

    def _check_reference_check_income_receipt(self, cr, uid, ids,
                                                        context=None):
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in DOCUMENT_GROUP['cash']:
                if doc.type == 'check_income_receipt' and \
                                                doc.state == 'draft':
                    if len(doc.child_ids) == 0:
                        return False
                return True
            return True

    def _check_reference_petty_payment_voucher(self, cr, uid, ids,
                                                        context=None):
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in DOCUMENT_GROUP['cash']:
                if doc.type == 'petty_payment_voucher' and \
                                                    doc.state == 'draft':
                    if len(doc.advanced_petty_payment_ids) == 0 and \
                                                    len(doc.line_ids) == 0:
                        return False
                return True
            return True

    def _check_delivery_date(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.delivery_date >= event.emission_date:
                return True
            else:
                return False
        return True

    def _check_date_of_receipt(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.date_of_receipt >= event.emission_date and\
                          event.date_of_receipt >= event.delivery_date:
                return True
            else:
                return False
        return True

    _columns = {
        'document_id':
                fields.many2one('df.finance.document', 'Financial document',
                                            required=True, ondelete="cascade"),
        'fund_type_id':
                fields.many2one('df.cash.fund', 'Cash Fund', required=True,
                                help="Cash fund associated with the document"),
        'currency':
            fields.related('fund_type_id', 'currency_id', 'name',
                           string='Currency', type="char"),
        'authorized_by':
                fields.many2one('hr.employee', 'Authorized by',
                                help="Select the person who authorized "
                                "the document"),
        'authorization_date':
                fields.date('Authorization date',
                            help="Select the date it was authorized"),
        'bank_slip':
                fields.char('Bank slip', size=64,
                            help="Number of the deposit (bank slip) issued by "
                            "the bank when you make a deposit."),
        'in_the_neighborhood':
                fields.boolean('In the neighborhood',
                            help="Select whether the trip will take place "
                            "inside of the locality boundaries"),
        'estimated_date_departure':
                fields.date('Estimate departure date',
                            help="Select the date which is expected to be "
                        "the departure of the person for whom the advanced "
                            "is issued."),
        'departure_date':
                fields.date('Departure date',
                            help="Select the departure date of the person "
                            "for whom the advanced is issued."),
        'estimated_date_return':
                fields.date('Estimate return date',
                            help="Select the date which is expected to be "
                            "the return of the person for whom the advanced "
                            "is issued"),
        'return_date':
                fields.date('Return date',
                            help="Select the return date of the "
                            "person for whom the advanced is issued."),
        'estimated_days':
                fields.integer('Estimated days',
                               help="This is the amount of days it is "
                               "estimated that it will last the travel"),
        'real_days':
                fields.integer('Real days',
                               help="This is the amount of days it "
                               "lasted the travel"),
        'lodging_days':
                fields.integer('Lodging days',
                               help="Enter the number of days that was "
                               "hosted the person for whom the advanced "
                               "was issued"),
        'liquidated_by':
                fields.reference('Liquidated/Returned by',
                             [('res.users', 'User'),
                              ('res.partner.address', 'Contact')], size=128,
                              help="Select the person who liquidated "
                              "the advanced"),
        'settlement_date':
                fields.date('Settlement/Return date',
                            help="Select the date when the advanced "
                            "was settled"),
        'guarded_by':
                fields.many2one('res.users', 'Guarded by',
                                help="Select the person who will guard "
                                "the advanced"),
        'deposit_date':
                fields.date('Deposit date',
                            state={'pend_deposit': [('requerid', True)]},
                            help="Date on which the deposit is "
                            "made at the bank"),
        'issued_for':
                fields.reference('Issued for',
                             [('res.users', 'User'),
                              ('res.partner.address', 'Contact')], size=128,
                            help="Person to whom the document is issued"),
        'parent_cash_id':
                fields.many2one('df.cash.document', 'Parent'),
        'child_cash_ids':
                fields.one2many('df.cash.document', 'parent_cash_id',
                                            "Cash's child document"),
        'payment_vouchers_ids':
                fields.one2many('df.cash.document', 'parent_cash_id',
                        domain=['|', \
                                ('type', '=', 'petty_payment_voucher'), \
                                ('type', '=', 'advanced_traveler_payment')],
                        string='Petty Payment Vouchers and '
                                            'Advanced Traveler Payment'),
        'advanced_petty_payment_ids':
                fields.one2many('df.cash.document', 'parent_cash_id',
                        domain=[('type', '=', 'advanced_petty_payment')],
                        string='Advanced Petty Payment'),
        'cash_income_receipt_ids':
                fields.one2many('df.cash.document', 'parent_cash_id',
                        domain=[('type', '=', 'cash_income_receipt')],
                        string='Cash Income Receipt'),
        'check_income_receipt_ids':
                fields.one2many('df.cash.document', 'parent_cash_id',
                        domain=[('type', '=', 'check_income_receipt')],
                        string='Check Income Receipt'),
        'fund_cancel':
                fields.boolean('Fund Cancel'),
    }

    _constraints = [
                    (_check_details_lines,
                    "Error! Must be at least one detail line item in the "
                        "cash document.",
                    ['line_ids']),
                    (_check_reference_reimbursement,
                    "Error! Must be at least one reference item in the "
                        "reimbursement.",
                    ['payment_vouchers_ids']),
                    (_check_reference_cash_deposit,
                    "Error! Must be at least one reference item in the "
                        "cash deposit.",
                    ['cash_income_receipt_ids']),
                    (_check_reference_check_deposit,
                    "Error! Must be at least one reference item in the "
                        "check deposit.",
                    ['check_income_receipt_ids']),
                    (_check_reference_check_income_receipt,
                    "Error! Must be at least one reference item in the "
                        "check income receipt.",
                    ['child_ids']),
                    (_check_reference_petty_payment_voucher,
                    "Error! Must be at least one detail line or one reference "
                        "item in the petty payment voucher.",
                    ['line_ids', 'advanced_petty_payment_ids']),
                    (_check_delivery_date,
                     "Error! The delevery date cannot be before the emission "
                         "date.",
                    ['delivery_date']),
                    (_check_date_of_receipt,
                     "Error! The receipt date cannot be before the emission "
                        "date and delivery date.",
                    ['date_of_receipt']),
    ]

#    _sql_constraints = {
#    }
#    def _fund_type_default(self, cr, uid, context=None):
#        filter = []
#        if context and 'fund_type' in context and context['fund_type']:
#            filter.append(('fund_type', 'in', context.get('fund_type', [])))
#        ids = self.pool.get('df.cash.fund').search(cr, uid, filter,
#                                                            context=context)
#        if ids:
#            return self.pool.get('df.cash.fund').browse(cr, uid, ids, \
#                                                        context=context)[0].id
#        return False
#
#    _defaults = {
#        'fund_type_id': _fund_type_default,
#    }

    def onchange_fundtype(self, cr, uid, ids, fund_type_id, emission_date,
                                            context=None, cash_options=None,
                                                        finance_options=None):
        global CASH_DOCUMENTS

        if context is None:
            context = {}
        document_type = context.get('type', False)
        flag = False
        flag1 = False
        if document_type in ['cash_income_receipt', 'cash_deposit']:
            flag = True
        elif document_type in ['check_income_receipt', 'check_deposit']:
            flag1 = True

        if ids:
            document = self.browse(cr, uid, ids[0], context=context)
            document_type = document.type

        if document_type and document_type in CASH_DOCUMENTS.keys():
            domain = []
            res = {}
            if fund_type_id:
                cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                                fund_type_id, context=context)
                fund_type = context.get('fund_type', [])
                if flag:
                    if cash_fund.fund_type not in fund_type or \
                        cash_fund.fund_state not in ['constituted'] or \
                        cash_fund.journal_id.id == False or \
                        cash_fund.type_ != 'cash':
                        res['fund_type_id'] = None
                elif flag1:
                    if cash_fund.fund_type not in fund_type or \
                        cash_fund.fund_state not in ['constituted'] or \
                        cash_fund.journal_id.id == False or \
                        cash_fund.type_ != 'check':
                        res['fund_type_id'] = None
                elif cash_fund.fund_type not in fund_type or \
                        cash_fund.fund_state not in ['constituted'] or \
                        cash_fund.journal_id.id == False:
                    res['fund_type_id'] = None
            if 'reference_id' in CASH_DOCUMENTS[document_type]:
                domain.append((CASH_DOCUMENTS[document_type]['reference_id'],
                                                                '=', False))
            if 'references' in CASH_DOCUMENTS[document_type] and \
                    CASH_DOCUMENTS[document_type]['references']:
                if 'references_state' in CASH_DOCUMENTS[document_type]:
                    references = CASH_DOCUMENTS[document_type]['references']
                    if len(references) > 1:
                        for i in range(len(references) - 1):
                            domain.append('|')
                    for reference in references:
                        domain.append('&')
                        domain.append(('type', '=', reference))
                        domain.append(('state', 'in',
                                       CASH_DOCUMENTS[document_type]
                                       ['references_state'][reference]))
                    domain.append(('emission_date', '<=', emission_date))
                else:
                    domain.append(('type', 'in',
                            CASH_DOCUMENTS[document_type]['references']))
            if 'same_cash_fund' in CASH_DOCUMENTS[document_type]:
                domain.append(('fund_type_id', '=', fund_type_id))
            if 'same_currency' in CASH_DOCUMENTS[document_type]:
                if fund_type_id:
                    domain.append(('company_bank_account_id.currency.id', '=',
                                   cash_fund.currency_id.id))
            if domain:
                options = {}
                if document_type != 'check_income_receipt':
                    if cash_options:
                        cash_options['list_view_options']['domain'] = domain
                        options = cash_options
                else:
                    if finance_options:
                        finance_options['list_view_options']['domain'] = domain
                        options = finance_options
                filters = dict.fromkeys(['cash_income_receipt_ids',
                                         'check_income_receipt_ids',
                                         'advanced_petty_payment_ids',
                                         'payment_vouchers_ids',
                                         'child_ids'],
                                        options)
                res['cash_income_receipt_ids'] = []
                res['check_income_receipt_ids'] = []
                res['advanced_petty_payment_ids'] = []
                res['payment_vouchers_ids'] = []
                res['child_ids'] = []
                return {'options': filters,
                        'value': res
                        }
            return {'value': res}
        return {}

    def onchange_test_amount(self, cr, uid, ids, line_ids, context=None):
        fd = self.pool.get('df.finance.document')
        finance_ids = []
        for finance_document in self.browse(cr, uid, ids, context=context):
            finance_ids.append(finance_document.document_id.id)
        return fd.onchange_test_amount(
                                    cr,
                                    uid,
                                    finance_ids,
                                    line_ids,
                                    context=context)

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        res = super(df_cash_document, self).fields_view_get(cr, user,
                                                    view_id, view_type,
                                                    context, toolbar=toolbar,
                                                    submenu=submenu)
        if view_type == 'search':
            list_state = self._status_bar(cr, user,
                                          context=context)
            res['fields']['state']['selection'] = list_state
            if 'type' in context:
                cat_ids = self.pool.get('df.finance.document').\
                                                _category_domain(cr, user,
                                                         context['type'],
                                                         context=context)
                res['fields']['type_id']['selection'] = cat_ids
            doc = etree.XML(res['arch'])
            type_doc = context.get('type', ' ')
            if type_doc == 'reimbursement':
                doc.attrib['string'] = _("Reimbursements")
            elif type_doc == 'advanced_traveler_payment':
                doc.attrib['string'] = _("Advanceds Travelers Payments")
            elif type_doc == 'advanced_petty_payment':
                doc.attrib['string'] = _("Advanceds Pettys Payments")
            elif type_doc == 'petty_payment_voucher':
                doc.attrib['string'] = _("Pettys Payments Vouchers")
            elif type_doc == 'cash_deposit':
                doc.attrib['string'] = _("Cash Deposits")
            elif type_doc == 'cash_income_receipt':
                doc.attrib['string'] = _("Cash Incomes Receipts")
            elif type_doc == 'check_deposit':
                doc.attrib['string'] = _("Checks Deposits")
            elif type_doc == 'check_income_receipt':
                doc.attrib['string'] = _("Checks Incomes Receipts")
            res['arch'] = etree.tostring(doc)
        elif view_type == 'tree':
            doc = etree.XML(res['arch'])
            if context.get('type'):
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_reimbursement']:
                    nodes = \
                          doc.xpath("//button[@name='doc_pend_reimbursement']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_deposit']:
                    nodes = doc.xpath("//button[@name='doc_pend_deposit']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_confirm']:
                    nodes = doc.xpath("//button[@name='doc_pend_confirm']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_liquidate']:
                    nodes = doc.xpath("//button[@name='doc_pend_liquidate']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_reimbursement']:
                    nodes = doc.xpath("//button[@name='doc_reimbursement']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in BUTTON_INVISIBLE_GROUP['doc_deposit']:
                    nodes = doc.xpath("//button[@name='doc_deposit']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in BUTTON_INVISIBLE_GROUP['doc_liquidate']:
                    nodes = doc.xpath("//button[@name='doc_liquidate']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in ['cash_income_receipt',
                                                'check_income_receipt']:
                    nodes = doc.xpath("//field[@name='parent_cash_id']")
                    for node in nodes:
                        node.set('string', _("Deposit"))
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in ['petty_payment_voucher',
                                            'advanced_traveler_payment']:
                    nodes = doc.xpath("//field[@name='parent_cash_id']")
                    for node in nodes:
                        node.set('string', _("Reimbursement"))
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in ['advanced_petty_payment']:
                    nodes = doc.xpath("//field[@name='parent_cash_id']")
                    for node in nodes:
                        node.set('string', _("Voucher"))
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                type_doc = context.get('type', ' ')
                if type_doc == 'reimbursement':
                    doc.attrib['string'] = _("Reimbursements")
                elif type_doc == 'advanced_traveler_payment':
                    doc.attrib['string'] = _("Advanceds Travelers Payments")
                elif type_doc == 'advanced_petty_payment':
                    doc.attrib['string'] = _("Advanceds Pettys Payments")
                elif type_doc == 'petty_payment_voucher':
                    doc.attrib['string'] = _("Pettys Payments Vouchers")
                elif type_doc == 'cash_deposit':
                    doc.attrib['string'] = _("Cash Deposits")
                elif type_doc == 'cash_income_receipt':
                    doc.attrib['string'] = _("Cash Incomes Receipts")
                elif type_doc == 'check_deposit':
                    doc.attrib['string'] = _("Checks Deposits")
                elif type_doc == 'check_income_receipt':
                    doc.attrib['string'] = _("Checks Incomes Receipts")
                res['arch'] = etree.tostring(doc)
        elif view_type == 'form':
            doc = etree.XML(res['arch'])
            if context.get('type'):
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_reimbursement']:
                    nodes = \
                          doc.xpath("//button[@name='doc_pend_reimbursement']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_deposit']:
                    nodes = doc.xpath("//button[@name='doc_pend_deposit']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_confirm']:
                    nodes = doc.xpath("//button[@name='doc_pend_confirm']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_pend_liquidate']:
                    nodes = doc.xpath("//button[@name='doc_pend_liquidate']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in \
                            BUTTON_INVISIBLE_GROUP['doc_reimbursement']:
                    nodes = doc.xpath("//button[@name='doc_reimbursement']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in BUTTON_INVISIBLE_GROUP['doc_deposit']:
                    nodes = doc.xpath("//button[@name='doc_deposit']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                if context['type'] in BUTTON_INVISIBLE_GROUP['doc_liquidate']:
                    nodes = doc.xpath("//button[@name='doc_liquidate']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
                type_doc = context.get('type', ' ')
                domain_cash = [
                           ('fund_type', 'in', context.get('fund_type', [])),
                           ('type_', 'in', ['cash']),
                           ('fund_state', 'in', ['constituted']),
                           ('journal_id', '!=', False)]
                domain_check = [
                           ('fund_type', 'in', context.get('fund_type', [])),
                           ('type_', 'in', ['check']),
                           ('fund_state', 'in', ['constituted']),
                           ('journal_id', '!=', False)]
                if type_doc == 'reimbursement':
                    doc.attrib['string'] = _("Reimbursement")
                    res['fields']['delivered_by']['string'] = _('Prepared by')
                    res['fields']['delivered_by']['help'] = \
                                        _('Person who prepares the document')

                    res['fields']['received_by']['string'] = _('Approved by')
                    res['fields']['received_by']['help'] = \
                                        _('Person approving the document')

                    res['fields']['delivery_date']['string'] = \
                                                    _('Date of preparation')
                    res['fields']['delivery_date']['help'] = \
                                      _('Date of preparation of the document')

                    res['fields']['date_of_receipt']['string'] = \
                                                            _('Approval date')
                    res['fields']['date_of_receipt']['help'] = \
                                            _('Approval date of the document')

                elif type_doc == 'advanced_traveler_payment':
                    doc.attrib['string'] = _("Advanced Traveler Payment")
                elif type_doc == 'advanced_petty_payment':
                    doc.attrib['string'] = _("Advanced Petty Payment")
                elif type_doc == 'petty_payment_voucher':
                    doc.attrib['string'] = _("Petty Payment Voucher")
                elif type_doc == 'cash_deposit':
                    doc.attrib['string'] = _("Cash Deposit")
                    res['fields']['fund_type_id']['domain'] = domain_cash
                elif type_doc == 'cash_income_receipt':
                    doc.attrib['string'] = _("Cash Income Receipt")
                    res['fields']['fund_type_id']['domain'] = domain_cash
                elif type_doc == 'check_deposit':
                    doc.attrib['string'] = _("Check Deposit")
                    res['fields']['fund_type_id']['domain'] = domain_check
                elif type_doc == 'check_income_receipt':
                    doc.attrib['string'] = _("Check Income Receipt")
                    res['fields']['fund_type_id']['domain'] = domain_check
                res['arch'] = etree.tostring(doc)
        return res

    def create(self, cr, uid, vals, context=None):
        if 'parent_cash_id' in vals:
            vals['parent_id'] = vals['parent_cash_id'] and \
                                self.browse(cr, uid, vals['parent_cash_id'],
                                        context=context).document_id.id or \
                                                                        False
        if context is None:
            context = {}
        cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                        vals['fund_type_id'], context=context)
        context.update({
                'currency_id': cash_fund.currency_id,
            })
        res = super(df_cash_document, self).create(cr, uid, vals,
                                                               context=context)
        # synchronize document's line according to his references
        parent = self.pool.get('df.finance.document')
        parent_ids = self.browse(cr, uid, res,
                                    context=context).parent_id.id or []
        parent.sync_lines(cr, uid, parent_ids, context=context)
        return res

    def write(self, cr, uid, ids, vals, context=None):
        if 'parent_cash_id' in vals:
            vals['parent_id'] = vals['parent_cash_id'] and \
                                self.browse(cr, uid, vals['parent_cash_id'],
                                        context=context).document_id.id or \
                                                                False
        if context is None:
            context = {}
        if vals.get('fund_type_id', False):
            cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                                        vals['fund_type_id'],
                                                        context=context)
            context.update({
                'currency_id': cash_fund.currency_id,
            })
            if not vals.get('line_ids', False):
                add_dic = {'letter_amount': ''}
                vals.update(add_dic)
        elif vals.get('line_ids', False):
            for cash_document in self.browse(cr, uid, ids, context=context):
                context.update({
                        'currency_id': cash_document.fund_type_id.currency_id,
                    })
        result = super(df_cash_document, self).write(cr, uid, ids, vals,
                                                                context)
        # synchronize document's line according to his references
        parent = self.pool.get('df.finance.document')
        parent_ids = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.parent_id:
                parent_ids[doc.parent_id.id] = True
        parent_ids = parent_ids.keys()
        parent.sync_lines(cr, uid, parent_ids, context=context)
        return result

    def unlink(self, cr, uid, ids, context=None):
        documents = self.read(cr, uid, ids, ['state', 'document_id', 'id'],
                                                          context=context)
        unlink_ids = []
        unlink_finance_ids = []
        for doc in documents:
            obj = self.browse(cr, uid, doc['id'], context=context)
            if doc['state'] in ('draft') and \
                                obj.fund_type_id.fund_type != 'payroll':
                unlink_ids.append(doc['id'])
                unlink_finance_ids.append(doc['document_id'][0])
            else:
                raise osv.except_osv(_('Invalid action !'),
                        _('You can not delete the document in this state.'))
        super(df_cash_document, self).unlink(cr, uid, unlink_ids,
                                                            context=context)
        return self.pool.get('df.finance.document').unlink(cr, uid,
                                                       unlink_finance_ids,
                                                            context=context)

    def doc_draft(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'draft', 'status_bar': 'draft'},
                                                               context=context)
        return True

    def doc_pend_deposit(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        talonary_data = self.pool.get('df.finance.document').\
                    _setting_talonary_sequence(cr, uid, [obj.document_id.id],
                                                context=context)
        date = obj.emission_date
        state_from = obj.state
        self.write(cr, uid, ids, {'code': talonary_data['next_val'],
                        'state': 'pend_deposit', 'status_bar': 'pend_deposit',
                                  'talonary_id': talonary_data['talonary_id']},
                                                context=context)
        state_hist_id = self.pool.get('df.finance.document'). \
                        _create_status_history(cr, uid, [obj.document_id.id],
                                                'pend_deposit', date, '',
                                                             context=context)
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in CASH_DOCUMENTS:
                if doc.type in ['check_income_receipt']:
                    context.update({'type': 'check',
                                            'date_pend_deposit': date})
                    for child in doc.child_ids:
                        self.pool.get('df.finance.document'). \
                        document_pend_depos(cr, uid, [child.id],
                                                            context=context)
                elif doc.type in ['cash_income_receipt']:
                    if self.pool.get('df.finance.document'). \
                        _check_period(cr, uid, [], date, context=context):
                        self.df_create_account_move(cr, uid, ids, obj,
                                                    state_from, 'pend_deposit',
                                                     obj.document_id.id, date,
                                                            state_hist_id,
                                                            context=context)
                    else:
                        raise osv.except_osv(_("Error"),
                                            _("This period is close"))
        context.update({'type': 'check_income_receipt'})
        return True

    def doc_pend_confirm(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        talonary_data = self.pool.get('df.finance.document').\
                _setting_talonary_sequence(cr, uid, [obj.document_id.id],
                                                context=context)
        self.write(cr, uid, ids, {'code': talonary_data['next_val'],
                     'state': 'pend_confirm', 'status_bar': 'pend_confirm',
                              'talonary_id': talonary_data['talonary_id']},
                                                    context=context)
        date = obj.emission_date
        self.pool.get('df.finance.document'). \
                      _create_status_history(cr, uid, [obj.document_id.id],
                                                'pend_confirm', date,
                                                       '', context=context)
        return True

    def doc_reimbursement(self, cr, uid, ids, context=None):
        global CASH_DOCUMENTS
        vals = {}
        toreimbursement = []
        finance_ids = []
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type in CASH_DOCUMENTS \
                    and doc.type in ['reimbursement',
                                        'advanced_traveler_payment']:
                toreimbursement.append(doc.id)
                finance_ids.append(doc.document_id.id)
                vals['state'] = 'reimbursement'
                vals['status_bar'] = 'reimbursement'
                context.update({'type': 'petty_payment_voucher'})
                date = doc.emission_date
                for child in doc.child_cash_ids:
                    self.write(cr, uid, [child.id], vals, context=context)
                    self.pool.get('df.finance.document'). \
                        _create_status_history(cr, uid, [child.document_id.id],
                                                    'reimbursement', date, '',
                                                             context=context)
        if toreimbursement:
            context.update({'type': 'reimbursement'})
            self.write(cr, uid, ids, {'state': 'reimbursement',
                                        'status_bar': 'reimbursement'},
                                                          context=context)
            self.pool.get('df.finance.document'). \
                        _create_status_history(cr, uid, finance_ids,
                                                'reimbursement', date, '',
                                                             context=context)
        return True

    def deposit_precondition(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if not doc.deposit_date or not doc.bank_slip:
                raise osv.except_osv(_('Error'),
                _('You must select the deposit date and write the number '
                            'of bank slip.'))
            if doc.deposit_date < doc.emission_date:
                raise osv.except_osv(_('Error !'),
                    _("The deposit date cannot be before the emission date."))
        return True

    def doc_deposit(self, cr, uid, ids, context=None):
        if self.deposit_precondition(cr, uid, ids, context=context):
            global CASH_DOCUMENTS
            vals = {}
            todeposit = []
            finance_ids = []
            for doc in self.browse(cr, uid, ids, context=context):
                state_from = doc.state
                if doc.type in CASH_DOCUMENTS \
                        and doc.type in ['check_deposit', 'cash_deposit',
                                'cash_income_receipt', 'check_income_receipt']:
                    todeposit.append(doc.id)
                    finance_ids.append(doc.document_id.id)
                    vals['state'] = 'deposited'
                    vals['status_bar'] = 'deposited'
                    date = doc.deposit_date
                    if doc.type in ['check_deposit', 'cash_deposit']:
                        vals['deposit_date'] = doc.deposit_date
                        for child in doc.child_cash_ids:
                            self.write(cr, uid, [child.id], vals,
                                                            context=context)
                            self.pool.get('df.finance.document'). \
                                      _create_status_history(cr, uid, \
                                                     [child.document_id.id],
                                                            'deposited', date,
                                                         '', context=context)
                            if doc.type in ['check_deposit']:
                                for grandson in child.child_ids:
                                    lote = doc.code + '-' + \
                                                                doc.bank_slip
                                    context.update({'lot': lote,
                                                     'date_deposit': date})
                                    self.pool.get('df.finance.document'). \
                                    document_deposited(cr, uid, [grandson.id],
                                                            context=context)
                    else:
                        for child in doc.child_ids:
                            self.pool.get('df.finance.document').write(cr,
                                       uid, [child.id],  vals, context=context)
                            self.pool.get('df.finance.document'). \
                              _create_status_history(cr, uid, [child.id],
                                                          'deposited', date,
                                                          '', context=context)
            if todeposit:
                self.write(cr, uid, todeposit, {'state': 'deposited',
                                   'status_bar': 'deposited'}, context=context)
                state_hist_id = self.pool.get('df.finance.document'). \
                            _create_status_history(cr, uid, finance_ids,
                                                        'deposited', date, '',
                                                               context=context)
                for doc in self.browse(cr, uid, todeposit, context=context):
                    if doc.type == 'cash_deposit':
                        if self.pool.get('df.finance.document'). \
                            _check_period(cr, uid, [], date, context=context):
                            self.df_create_account_move(cr, uid, ids, doc,
                                                   state_from, 'deposited',
                                                     doc.document_id.id, date,
                                                               state_hist_id,
                                                              context=context)
                        else:
                            raise osv.except_osv(_("Error"),
                                                _("This period is close"))
            return True

    def doc_cancel(self, cr, uid, ids, context=None):
        finance_ids = []
        for doc in self.browse(cr, uid, ids, context=context):
            finance_ids.append(doc.document_id.id)
        wiz_view = self.pool.get('df.finance.document'). \
                _show_wizard_history(cr, uid, finance_ids, finance_ids,
                                    doc.state, 'cancelled', context=context)
        return wiz_view

    def _case1(self, cr, uid, doc_id, old_state, new_state, context=None):
        if context is None:
            context = {}
        if doc_id:
            doc_obj = self.browse(cr, uid, doc_id, context=context)

            cash_account = ''
            operation = False
            operation_creditor = False
            cash_account_creditor = False

            if new_state == 'pend_deposit' and old_state == 'draft':
                cash_account = doc_obj.fund_type_id.journal_id.\
                                                default_debit_account_id.id
                cash_account_creditor = True
                operation = True
                operation_creditor = False
            result = {'cash_account': cash_account,
                  'cash_account_creditor': cash_account_creditor,
                  'operation_creditor': operation_creditor,
                  'operation': operation}
            return result

    def _case2(self, cr, uid, doc_id, old_state, new_state, context=None):
        if context is None:
            context = {}
        if doc_id:
            doc_obj = self.browse(cr, uid, doc_id, context=context)

            cash_account = ''
            bank_account = ''
            bank_account_creditor = False
            cash_account_creditor = False

            if new_state == 'deposited' and old_state == 'pend_deposit':
                cash_account = doc_obj.fund_type_id.journal_id.\
                                                default_credit_account_id.id
                cash_account_creditor = False
                bank_account = \
                                doc_obj.company_bank_account_id.journal_id.\
                                                  default_debit_account_id.id
                bank_account_creditor = True
            result = {'cash_account': cash_account,
                  'cash_account_creditor': cash_account_creditor,
                  'bank_account_creditor': bank_account_creditor,
                  'bank_account': bank_account}
            return result

    def _case3(self, cr, uid, doc_id, old_state, new_state, context=None):
        if context is None:
            context = {}
        if doc_id:
            doc_obj = self.browse(cr, uid, doc_id, context=context)

            cash_account = ''
            operation = False
            operation_creditor = False
            cash_account_creditor = False

            cash_account = doc_obj.fund_type_id.journal_id.\
                                                default_credit_account_id.id
            if new_state == 'pend_liquidate' and old_state == 'draft':
                cash_account_creditor = False
                operation = True
                operation_creditor = True
            elif new_state == 'returned' and old_state == 'pend_liquidate':
                cash_account_creditor = True
                operation = True
                operation_creditor = False
            result = {'cash_account': cash_account,
                  'cash_account_creditor': cash_account_creditor,
                  'operation_creditor': operation_creditor,
                  'operation': operation,
                  'amount_lines': self._sum_amount_lines(cr, uid, doc_id,
                                                            doc_obj, context)}
            return result

    def _case4(self, cr, uid, doc_id, old_state, new_state, context=None):
        if context is None:
            context = {}
        if doc_id:
            property_account = False
            operation = False
            operation_creditor = False
            property_account_creditor = False

            if new_state == 'liquidated' and old_state == 'pend_liquidate':
                property_account = True
                property_account_creditor = True
                operation = True
                operation_creditor = False
            result = {'property_account': property_account,
                  'property_account_creditor': property_account_creditor,
                  'operation_creditor': operation_creditor,
                  'operation': operation,
                  'amount_used_lines': True}
            return result

    def _case5(self, cr, uid, doc_id, old_state, new_state, context=None):
        if context is None:
            context = {}
        if doc_id:
            doc_obj = self.browse(cr, uid, doc_id, context=context)

            cash_account = ''
            operation = False
            operation_creditor = True
            cash_account_creditor = False

            if new_state == 'liquidated' and old_state == 'pend_liquidate':
                cash_account = doc_obj.fund_type_id.journal_id.\
                                                default_credit_account_id.id
                cash_account_creditor = True
                operation = True
                operation_creditor = False
            result = {'cash_account': cash_account,
                  'cash_account_creditor': cash_account_creditor,
                  'operation_creditor': operation_creditor,
                  'operation': operation,
                  'difference': doc_obj.amount - \
                                self._sum_amount_used_lines(cr,
                                                uid, doc_id, doc_obj, context)}
            return result

    def _account_select(self, cr, uid, doc_id, old_state, new_state,
                        context=None):
        if context is None:
            context = {}
        if doc_id and old_state and new_state:
            doc_obj = self.browse(cr, uid, doc_id, context=context)
            type_doc = doc_obj.type
            #      case 1
            if type_doc == 'cash_income_receipt':
                data = self._case1(cr, uid, doc_id, old_state, new_state,
                            context=context)
            #      case 2
            if type_doc == 'cash_deposit':
                data = self._case2(cr, uid, doc_id, old_state, new_state,
                            context=context)
            #      case 3
            if type_doc in ['advanced_petty_payment',
                                        'advanced_traveler_payment'] and \
                                            new_state == 'pend_liquidate' or \
                                                    new_state == 'returned':
                data = self._case3(cr, uid, doc_id, old_state, new_state,
                                                            context=context)
            #      case 4-5
            if type_doc in ['advanced_petty_payment',
                                        'advanced_traveler_payment'] and \
                                            new_state == 'liquidated':
                if 'surplus' in context and context['surplus']:
                    data = self._case5(cr, uid, doc_id, old_state,
                                   new_state, context=context)
                    context.pop('surplus')
                else:
                    data = self._case4(cr, uid, doc_id, old_state,
                                           new_state, context=context)
            #Recorrer el DF e ir creando las lineas
            move_data_lines = []
            if 'bank_account' in data and data['bank_account']:
                move_line = {}
                move_line['name'] = doc_obj.code or '/'
                if data['bank_account_creditor']:
                    move_line['credit'] = 0.00
                    move_line['debit'] = doc_obj.amount
                else:
                    move_line['debit'] = 0.00
                    move_line['credit'] = doc_obj.amount
                move_line['account_id'] = data['bank_account']
                if doc_obj.partner_id:
                    move_line['partner_id'] = doc_obj.partner_id.id
                else:
                    move_line['partner_id'] = doc_obj.company_id.partner_id.id
                if doc_obj.due_date:
                    move_line['date_maturity'] = doc_obj.due_date
                else:
                    move_line['date_maturity'] = False
                move_data_lines.append(move_line)

            if 'cash_account' in data and data['cash_account']:
                move_line = {}
                move_line['name'] = doc_obj.code or '/'
                if data['cash_account_creditor']:
                    move_line['credit'] = 0.00
                    if 'amount_lines' in data:
                        move_line['debit'] = data['amount_lines']
                    elif 'difference' in data:
                        move_line['debit'] = data['difference']
                    else:
                        move_line['debit'] = doc_obj.amount
                else:
                    move_line['debit'] = 0.00
                    if 'amount_lines' in data:
                        move_line['credit'] = data['amount_lines']
                    elif 'difference' in data:
                        move_line['credit'] = data['difference']
                    else:
                        move_line['credit'] = doc_obj.amount
                move_line['account_id'] = data['cash_account']
                if doc_obj.partner_id:
                    move_line['partner_id'] = doc_obj.partner_id.id
                else:
                    move_line['partner_id'] = doc_obj.company_id.partner_id.id
                if doc_obj.due_date:
                    move_line['date_maturity'] = doc_obj.due_date
                else:
                    move_line['date_maturity'] = False
                move_data_lines.append(move_line)

            if 'operation' in data and data['operation']:
                for line in doc_obj.line_ids:
                    move_line = {}
                    move_line['name'] = doc_obj.code or '/'
                    if data['operation_creditor']:
                        move_line['credit'] = 0.00
                        if 'amount_used_lines' in data:
                            move_line['debit'] = line.amount_used
                        elif 'difference' in data:
                            move_line['debit'] = line.amount - line.amount_used
                        else:
                            move_line['debit'] = line.amount
                    else:
                        move_line['debit'] = 0.00
                        if 'amount_used_lines' in data:
                            move_line['credit'] = line.amount_used
                        elif 'difference' in data:
                            move_line['credit'] = \
                                                line.amount - line.amount_used
                        else:
                            move_line['credit'] = line.amount
                    if data['operation'] == True:
                        if line.concept_id.property_account_id:
                                move_line['account_id'] = line.concept_id.\
                                                        property_account_id.id
                        else:
                            raise osv.except_osv(_("Error!"),
                                                 _("You must define the "
                                                   "operation account."))
                    if doc_obj.partner_id:
                        move_line['partner_id'] = doc_obj.partner_id.id
                    else:
                        move_line['partner_id'] = \
                                            doc_obj.company_id.partner_id.id
                    if doc_obj.due_date:
                        move_line['date_maturity'] = doc_obj.due_date
                    else:
                        move_line['date_maturity'] = False
                    if line.analytic_id:
                        move_line['analytic_account_id'] = line.analytic_id.id
                    move_data_lines.append(move_line)

            if 'property_account' in data and data['property_account']:
                for line in doc_obj.line_ids:
                    move_line = {}
                    move_line['name'] = doc_obj.code or '/'
                    if data['property_account_creditor']:
                        move_line['credit'] = 0.00
                        move_line['debit'] = line.amount_used
                    else:
                        move_line['debit'] = 0.00
                        move_line['credit'] = line.amount_used
                    if data['property_account'] == True:
                        move_line['account_id'] = line.property_account_id.id
                    if doc_obj.partner_id:
                        move_line['partner_id'] = doc_obj.partner_id.id
                    else:
                        move_line['partner_id'] = \
                                            doc_obj.company_id.partner_id.id
                    if doc_obj.due_date:
                        move_line['date_maturity'] = doc_obj.due_date
                    else:
                        move_line['date_maturity'] = False
                    if line.analytic_id:
                        move_line['analytic_account_id'] = line.analytic_id.id
                    move_data_lines.append(move_line)

        return move_data_lines

    def df_create_account_move(self, cr, uid, ids, document, state_from,
                               state_to, doc_id, date, state_hist_id,
                               context=None):
        move_lines_data = self._account_select(cr, uid, ids[0], state_from,
                                               state_to, context=context)
        move_id = self.pool.get('df.finance.document'). \
                finance_document_create_account_move(cr, uid, [doc_id],
                                 date, state_from, state_to, move_lines_data,
                                   context=context)
        if state_hist_id:
            self.pool.get('df.finance.state.historic').write(cr, uid,
                                         [state_hist_id], {'move_id': move_id})
        if document.type in ['advanced_petty_payment',
                                        'advanced_traveler_payment']:
            self.pool.get('account.move').write(cr, uid,
                                     [move_id], {'cash_id': ids[0]})

    def _check_property_accounts(self, cr, uid, ids, obj, context=None):
        for lines in obj.line_ids:
            if lines.property_account_id.id == False:
                raise osv.except_osv(_('Error'), _('All lines must be '
                                            'associated with an account.'))
        return True

    def _sum_amount_lines(self, cr, uid, ids, doc, context=None):
        sum_ = 0.0
        for lines in doc.line_ids:
            sum_ += lines.amount
        return sum_

    def _sum_amount_used_lines(self, cr, uid, ids, doc, context=None):
        sum_ = 0.0
        for lines in doc.line_ids:
            sum_ += lines.amount_used
        return sum_

df_cash_document()


class df_finance_document_line(osv.osv):
    _name = "df.finance.document.line"
    _description = "Cash Document line"
    _inherit = 'df.finance.document.line'

    _columns = {
        'amount_used':
                fields.float('Amount Used',
                             help="Amount used of advance"),
#        'concept_id':
#                fields.many2one('df.concept', 'Concept'),
#        'state':
#                fields.related('document_id', 'state', type='char',
#                                   string='State', invisible=True),
#        'type':
#                fields.related('document_id', 'type_id', 'type_id', 'type',
#                                type='char', string='Type', invisible=True),
# 	     Version 2.0 Indicadores
#		'indicator_nature':
#                fields.char('Indicator Nature', size=20, store=False,
#                            ),
        'income':
                fields.boolean('Income', store=False, invisible=True),
        'outcome':
                fields.boolean('Outcome', store=False, invisible=True),
        'property_account_id':
            fields.property('df.finance.document.line', type='many2one',
                relation='account.account',
                string='Associated expense account',
                method=True, view_load=True),
    }

    _defaults = {
                 'state': lambda *a: 'draft',
                 'type': lambda self, cr, uid, context: context['type_id'] if
                                                    context and 'type_id' in
                                                    context else '',
#                Version 2.0 Indicadores
#				'indicator_nature': lambda self, cr, uid, context: \
#                                    'income' if 'nature' in
#                                    context and context['nature'] == 'credit'
#                                                    else 'outcome',
                'income': lambda self, cr, uid, context: True if 'nature' in
                                    context and context['nature'] == 'credit'
                                                    else False,
                'outcome': lambda self, cr, uid, context: True if 'nature' in
                                    context and context['nature'] == 'debit'
                                                    else False,
    }

    def onchange_indicator_concept(self, cr, uid, ids, indicator_id,
                                                concept_id, context=None):
        if context is None:
            context = {}

        if indicator_id:
            dom = {}
            pool_indicator = self.pool.get('df.indicator')
            obj_indicator = pool_indicator.browse(cr, uid, indicator_id,
                                                  context=context)
            if obj_indicator.type != 'normal' or obj_indicator.cash != True:
                dom = {'value': {'indicator_id': None}}
            elif 'nature' in context and context['nature'] == 'credit' and \
                obj_indicator.income != True:
                dom = {'value': {'indicator_id': None}}
            elif 'nature' in context and context['nature'] == 'debit' and \
                obj_indicator.outcome != True:
                dom = {'value': {'indicator_id': None}}
            else:
                dom = {'domain': {'concept_id':
                                  [('indicator_id', '=', indicator_id)]
                                }}
                if concept_id:
                    pool_concept = self.pool.get('df.concept')
                    if pool_concept.browse(cr, uid, concept_id,
                         context=context).indicator_id.id != indicator_id or \
                         not self.pool.get('df.concept').browse(cr, uid,
                           concept_id, context=context).property_account_id.id:
                        dom.update({'value': {'concept_id': ''}})
            return dom

        elif concept_id:
            return {
                    'value': {
                            'indicator_id': self.pool.get('df.concept').\
                                browse(cr, uid, concept_id, context=context).\
                                indicator_id.id
                            }
                    }
#    def show_update_detail_line_wizard(self, cr, uid, ids, context=None):
#        wiz = self.pool.get('df.finance.document.line.update'). \
#                        browse(cr, uid, ids[0])
#        obj = self.browse(cr, uid, ids[0], context)
#        amount = obj.amount
#        note = obj.note
#        document_id = obj.document_id.id
#        indicator_id = obj.indicator_id.id
#        analytic_id = obj.analytic_id.id
#        concept_id = obj.concept_id.id
#        detail_line_id = obj.id
#        wiz_view = wiz.open_financial_document_line_update(amount,
#                            note, document_id, indicator_id,
#                                analytic_id, concept_id, detail_line_id,
#                                    context)
#        return wiz_view

    def show_update_detail_line_wizard(self, cr, uid, ids, context=None):
        if context.get('type_id') in DOCUMENT_GROUP['cash']:
            wiz = self.pool.get('df.cash.document.line.update'). \
                            browse(cr, uid, ids[0])
            obj = self.browse(cr, uid, ids[0], context)
            amount = obj.equivalent_amount
            amount_used = obj.amount_used
            property_account_id = obj.property_account_id.id
            note = obj.note
            document_id = obj.document_id.id
    #        document_id = self.pool.get('df.cash.document').search(cr, uid,
    #                                      [('document_id', '=', document_id)],
    #                                                         context=context)
            indicator_id = obj.indicator_id.id
            analytic_id = obj.analytic_id.id
            concept_id = obj.concept_id.id
            detail_line_id = obj.id
            wiz_view = wiz.open_financial_document_line_update(amount,
                                amount_used, note, document_id, indicator_id,
                                    analytic_id, concept_id, detail_line_id,
                                         property_account_id, context)
            return wiz_view
        else:
            return super(df_finance_document_line, self). \
                show_update_detail_line_wizard(cr, uid, ids, context=context)

df_finance_document_line()


class df_financial_document_extension(osv.osv):
    _inherit = "df.finance.document"

    def _amount_compute(self, cr, uid, ids, field_name, args, context=None):
        """return the total amount according to each line amount"""
        global CASH_DOCUMENTS

        # languange in what the current user has the ui (user interface)
        # can be extracted from the context but we always not have context
        lang = ((self.pool.get('res.users').browse(cr, uid, uid,
                                                context=context).context_lang)\
                                                .split('_')[0]).strip()
        ioc_obj = self.pool.get('df.cash.document')
        # field in the cash document model that reference
        # the financial document
        ioc_fld = ioc_obj._inherits[self._name]
        # call the inherited parent method to compute result
        result = super(df_financial_document_extension, self). \
            _amount_compute(cr, uid, ids, field_name, args, context=context)
        # for cash documents try to express the amount_letter fields according
        # to his cash fund currency
        cash_doc_ids = ioc_obj.search(cr, uid,
                                      [('type', 'in', CASH_DOCUMENTS.keys()),
                                       (ioc_fld, 'in', ids)], context=context)
        if cash_doc_ids:
            for cash_document in ioc_obj.browse(cr, uid, cash_doc_ids,
                                                        context=context):
                if cash_document.type == 'petty_payment_voucher' or \
                                    cash_document.type == 'reimbursement':
                    # if the document has line sum the amount_used of each
                    if cash_document.line_ids:
                        result[cash_document.document_id.id]['amount'] = 0.00
                        for line in cash_document.line_ids:
                            result[cash_document.document_id.id]['amount'] += \
                                                            line.amount_used
                if cash_document.fund_type_id and \
                                    cash_document.fund_type_id.currency_id:
                    currency = cash_document.fund_type_id.currency_id
                    document_id = cash_document.document_id.id
                    result[document_id]['letter_amount'] = \
                            amount_to_text(result[document_id]['amount'],
                                                        lang, currency.symbol)
        # return the compute amount
        return result

    def sync_lines(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if sync_lines_mutex.acquire(False):
            try:
                global FINANCIAL_DOCUMENTS
                if isinstance(ids, (int, long)):
                    ids = [ids]
                for doc in self.browse(cr, uid, ids, context=context):
                    if (doc.type in FINANCIAL_DOCUMENTS and \
                        FINANCIAL_DOCUMENTS[doc.type]['sync_lines']) or \
                       (doc.type in FINANCIAL_DOCUMENTS and context and \
                        'force_sync' in context and doc.type in \
                                                        context['force_sync']):
                        # obtain currently lines of the document
                        current_lines = []
                        if len(doc.line_ids):
                            for line in doc.line_ids:
                                if line.analytic_id:
                                    current_lines.append((line.id,
                                              line.indicator_id.id,
                                              line.analytic_id.id,
                                              line.concept_id.id,
                                              line.equivalent_amount,
                                              line.amount_used))
                                else:
                                    current_lines.append((line.id,
                                              line.indicator_id.id,
                                              False,
                                              line.concept_id.id,
                                              line.equivalent_amount,
                                              line.amount_used))
                        # compute term lines from reference document
                        term_lines = {}
                        if len(doc.child_ids):
                            for term in doc.child_ids:
                                if len(term.line_ids):
                                    for line in term.line_ids:
                                        if line.analytic_id:
                                            if not (line.indicator_id.id,
                                                    line.analytic_id.id,
                                                    line.concept_id.id) in \
                                                    term_lines.keys():
                                                term_lines.setdefault((line.\
                                                          indicator_id.id,
                                                    line.analytic_id.id,
                                                    line.concept_id.id),
                                                    (line.equivalent_amount,
                                                     line.amount_used))
                                            else:
                                                tuple_ = term_lines.pop((line.\
                                                        indicator_id.id,
                                                        line.analytic_id.id,
                                                        line.concept_id.id))
#                                                if tuple_[2] == line.\
#                                                              concept_id.id:
#                                                    concept = tuple_[2]
#                                                else:
#                                                    concept = False
                                                term_lines.setdefault((line.\
                                                        indicator_id.id,
                                                        line.analytic_id.id,
                                                        line.concept_id.id),
                                                        (tuple_[0] + \
                                                    line.equivalent_amount,
                                                    tuple_[1] + \
                                                    line.amount_used))
                                        else:
                                            if not (line.indicator_id.id,
                                                    False,
                                                    line.concept_id.id) in \
                                                    term_lines.keys():
                                                term_lines.setdefault((line.\
                                                     indicator_id.id, False,
                                                      line.concept_id.id),
                                                      (line.equivalent_amount,
                                                         line.amount_used))
                                            else:
                                                tuple_ = term_lines.pop((line.\
                                                        indicator_id.id,
                                                        False,
                                                        line.concept_id.id))
#                                                if tuple_[2] == line.\
#                                                              concept_id.id:
#                                                    concept = tuple_[2]
#                                                else:
#                                                    concept = False
                                                term_lines.setdefault((line.\
                                                    indicator_id.id,
                                                    False, line.concept_id.id),
                                                    (tuple_[0] + \
                                                    line.equivalent_amount,
                                                    tuple_[1] + \
                                                    line.amount_used))
                        # prepare for synchronization
                        lines = []
                        # remove lines that are not in reference lines
                        lines.extend([(2, line[0]) for line in \
                                  filter(lambda l: not (l[1], l[2], l[3]) in \
                                        term_lines.keys(), current_lines)])
                        # update lines that are in reference lines
                        lines.extend([(1, line[0],
                                       {
                                        'indicator_id': line[1],
                                        'analytic_id': line[2],
                                        'amount': line[4],
                                        'amount_used': line[5],
                                        'concept_id': line[3]
                              })
                            for line in filter(lambda l: (l[1], l[2], l[3]) \
                                        in term_lines.keys(), current_lines)])
                        #retrieve indicator of each line for compare again
                        #reference line indicators
                        line_indicators = \
                                    [(line[1], line[2], line[3]) \
                                                    for line in current_lines]
                        # add term lines that has not been founded in lines
#                        for line in filter(lambda l: not l[0] \
#                                                    in line_indicators,
#                                            term_lines.iteritems()):
                        lines.extend([(0, 0, {'indicator_id': line[0][0],
                                              'analytic_id': line[0][1],
                                              'amount': line[1][0],
                                              'amount_used': line[1][1],
                                              'concept_id': line[0][2]
                                              })
                                    for line in filter(lambda l: not l[0] \
                                                        in line_indicators,
                                            term_lines.iteritems())])
                        self.write(cr, uid, [doc.id], {'line_ids': lines},
                                   context=context)
            finally:
                sync_lines_mutex.release()

    def _cash2finance(self, cr, uid, ids, context=None):
        """ return the financial document reference"""

        result = {}
        for document in self.pool.get('df.cash.document').browse(cr, uid,
                                                        ids, context=context):
            result[document.document_id.id] = True
        return result.keys()

    def _line2doc(self, cr, uid, ids, context=None):
        fd = self.pool.get('df.finance.document')
        return super(df_financial_document_extension, fd)._line2doc(cr,
                                                    uid, ids, context=context)

    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        if context.get('type') in CASH_DOCUMENTS.keys():
            cash_doc = self.pool.get('df.cash.document')
            res = cash_doc._status_bar(cr, user, context=context)
        else:
            res = super(df_financial_document_extension, self).\
                                    _status_bar(cr, user, context)
        return res

    def _get_journal(self, cr, uid, ids, field_name, arg, context=None):
        result = {}
        if ids:
            for doc in self.browse(cr, uid, ids, context=context):
                if doc.type in DOCUMENT_GROUP['cash'] \
                           or doc.type in ['check'] and doc.nature == 'credit'\
                                and doc.state in ['pend_depos', 'expired',
                                                     'cancelled', 'deposited']:
                    pool_ = self.pool.get('df.cash.document')
                    cash_ids = pool_.search(cr, uid,
                                           [('document_id', 'in', ids)],
                                                              context=context)
                    if cash_ids:
                        cash_obj = self.pool.get('df.cash.document').browse(cr,
                                                                           uid,
                                                                    cash_ids,
                                                               context=context)
                        for obj in cash_obj:
                            journal_id = obj.fund_type_id.journal_id.id
                            result[doc.id] = journal_id
                else:
                    return super(df_financial_document_extension, self).\
                                        _get_journal(cr, uid, ids,
                                            field_name, arg, context=context)
            return result

    def _get_currency(self, cr, uid, ids, field_name, arg, context=None):
        result = {}
        if ids:
            for obj in  self.browse(cr, uid, ids, context=context):
                if obj.type in DOCUMENT_GROUP['cash']:
                    pool_ = self.pool.get('df.cash.document')
                    cash_ids = pool_.search(cr, uid, [('document_id', 'in',
                                                       ids)], context=context)
                    if cash_ids:
                        for document in pool_.browse(cr, uid, cash_ids,
                                                     context=context):
                            if document.type in CASH_DOCUMENTS:
                                result[obj.id] = document.fund_type_id.\
                                                                currency_id.id
                        return result
                    else:
                        for document in self.browse(cr, uid, ids,
                                                    context=context):
                            result[obj.id] = document.company_id.\
                                                                currency_id.id
                        return result
                else:
                    return super(df_financial_document_extension, self).\
                                        _get_currency(cr, uid, ids,
                                            field_name, arg, context=context)

    _columns = {
        'amount':
            fields.function(_amount_compute, string='Amount',
                     digits_compute=dp.get_precision('Account'), type='float',
                     multi='amount_compute',
#                     store=True,
                     store={
                         'df.finance.document': (lambda s, c, u, i, ctx=None:
                                                 i, ['child_ids', 'line_ids'],
                                                 20),
                          'df.cash.document': (_cash2finance, [
                                               'petty_payment_vouchers_ids',
                                               'advanced_traveler_payment_ids',
                                               'advanced_petty_payment_ids',
                                               'cash_income_receipt_ids',
                                               'check_income_receipt_ids',
                                               ], 10),
                         'df.finance.document.line': (_line2doc,
                                                            ['amount'], 10),
                     },
                     method=True),
        'letter_amount':
            fields.function(_amount_compute, string='Letter Amount',
                     type='char', size=255, multi='amount_compute',
#                     store=True,
                     store={
                         'df.finance.document': (lambda s, c, u, i,
                                                 ctx=None: i,
                                                 ['child_ids', 'line_ids'],
                                                 20),
                         'df.cash.document': (_cash2finance, [
                                               'petty_payment_vouchers_ids',
                                               'advanced_traveler_payment_ids',
                                               'advanced_petty_payment_ids',
                                               'cash_income_receipt_ids',
                                               'check_income_receipt_ids',
                                               ], 10),
                         'df.finance.document.line': (_line2doc,
                                                            ['amount'], 10),
                     },
                     method=True),
        'status_bar':
            fields.selection(_status_bar, 'Status Bar'),
        'type_ref':
            fields.related('type_id', 'type_id', 'type',
                           type='char', string='type', invisible=True),
        'journal_id': fields.function(_get_journal, type='many2one',
                                       relation='account.journal',
                                       string='Journal',
                                       store={
                                 'df.finance.document': (lambda s, c, u, i,
                                                         ctx=None: i, [], 20),
                                 'df.cash.document': (_cash2finance, [], 10),
                                            }),
        'currency_id': fields.function(_get_currency, type='many2one',
                                       relation='res.currency',
                                       string='Currency',
                                       store={
                                 'df.finance.document': (lambda s, c, u, i,
                                                         ctx=None: i, [], 20),
                                 'df.cash.document': (_cash2finance, [], 10)}),
}

    def onchange_company_data(self, cr, uid, ids, company_id,
                              company_bank_account_id, context=None):
        ''' filter the fund type according to the company bank account currency
            or the company currency
        '''
        global CASH_DOCUMENTS
        if context is None:
            context = {}
        rs = super(df_financial_document_extension, self).\
                                onchange_company_data(
                                    cr,
                                    uid,
                                    ids,
                                    company_id,
                                    company_bank_account_id,
                                    context=context)
        fund_type = context['type'] if 'type' in context else ''
        if ids:
            res = self.browse(cr, uid, ids, context=context)
            if res:
                if isinstance(ids, (int, long)):
                    fund_type = res.type_id.type_id.type
                else:
                    fund_type = res[0].type_id.type_id.type
        currency = None
        if company_id:
            obj = self.pool.get('res.company')
            currency = obj.browse(cr,
                                  uid,
                                  company_id,
                                  context=context).currency_id
        if company_bank_account_id:
            obj = self.pool.get('res.partner.bank')
            currency = obj.browse(cr,
                                  uid,
                                  company_bank_account_id,
                                  context=context).currency
        domain = []
        if 'fund_type' in context and context['fund_type']:
            domain.append(('fund_type', 'in', context.get('fund_type', [])))
        if 'fund_state' in context and context['fund_state']:
            domain.append(('fund_state', '=', context.get('fund_state', '')))
        if currency and fund_type in ['cash_deposit', 'check_deposit']:
            domain.append(('currency_id', '=', currency.id))
        if 'type' in context:
            if context['type'] in ['cash_income_receipt', 'cash_deposit']:
                domain.append(('type_', '=', 'cash'))
            elif context['type'] in ['check_income_receipt', 'check_deposit']:
                domain.append(('type_', '=', 'check'))
        domain.append(('journal_id', '!=', False))
        if domain:
            rs['domain']['fund_type_id'] = domain
        return rs

    def _check_income_receipt(self, cr, uid, doc_id, context=None):
        if context is None:
            context = {}
        result = {'cash_account': '',
                  'bank_account': '',
                  'cash_account_creditor': False,
                  'bank_account_creditor': True}
        if doc_id:
            pool = self.pool.get('df.cash.document')
            doc_fin = self.browse(cr, uid, doc_id, context=context)
            parent_cash_ids = pool.search(cr, uid, [('document_id', '=',
                                                 doc_fin.parent_id.id)],
                                                              context=context)
            parent_doc_cash = pool.browse(cr, uid, parent_cash_ids,
                                                        context=context)
            cash_account = parent_doc_cash[0].fund_type_id.journal_id.\
                                                  default_credit_account_id.id
            bank_account = doc_fin.company_bank_account_id.journal_id.\
                                                 default_debit_account_id.id
            result = {'cash_account': cash_account,
                      'bank_account': bank_account,
                      'cash_account_creditor': False,
                      'bank_account_creditor': True}
        return result

    def _check_in_cash(self, cr, uid, doc_id, old_state, new_state,
                       context=None):
        if context is None:
            context = {}
        result = {'account_for_lines': '',
                  'bank_account': '',
                  'account_for_lines_creditor': False,
                  'bank_account_creditor': False,
                  'operation': False}
        if doc_id:
            pool = self.pool.get('df.cash.document')
            doc_fin = self.browse(cr, uid, doc_id, context=context)
            partner = doc_fin.partner_id
            parent_cash_ids = pool.search(cr, uid, [('document_id', '=',
                                                doc_fin.parent_id.id)],
                                                              context=context)
            parent_doc_cash = pool.browse(cr, uid, parent_cash_ids,
                                                            context=context)
            cash_account = False
            if parent_doc_cash:
                if(old_state == 'reviewed' and new_state == 'pend_depos'):
                    cash_account = parent_doc_cash[0].fund_type_id.journal_id.\
                                                    default_debit_account_id.id
                    bank_account_credit = True
                    account_for_lines_credit = False
                    account_for_lines = partner.property_account_receivable.id
                elif(old_state == 'pend_depos' and new_state == 'reviewed' or \
                                                        new_state == 'cancel'):
                    cash_account = parent_doc_cash[0].fund_type_id.journal_id.\
                                                    default_debit_account_id.id
                    bank_account_credit = False
                    account_for_lines_credit = True
                    account_for_lines = partner.property_account_receivable.id
                elif(old_state == 'pend_depos' and new_state == 'expired ' or
                                                        new_state == 'cancel'):
                    cash_account = parent_doc_cash[0].fund_type_id.journal_id.\
                                                default_credit_account_id.id
                    bank_account_credit = False
                    account_for_lines_credit = True
                    account_for_lines = partner.\
                                        property_account_receivable.id
            if not cash_account:
                raise osv.except_osv(_("Error!"), _("You must define the "
                                                            "cash account."))
            result = {'account_for_lines': account_for_lines,
                      'bank_account': cash_account,
                      'account_for_lines_creditor': account_for_lines_credit,
                      'bank_account_creditor': bank_account_credit,
                      'operation': False}
        return result

df_financial_document_extension()


class df_change_state_step_extension(osv.osv):
    _inherit = "df.change.state.step"

    def save_state_information(self, cr, uid, ids, context=None):
        flag = False
        if context['type'] in CASH_DOCUMENTS:
            finance_document_id = context['document_id']
            pool = self.pool.get('df.finance.document')
            children_ids = pool.search(cr, uid, [('parent_id', '=',
                                                     finance_document_id)],
                                                              context=context)
            if FINANCIAL_DOCUMENTS[context['type']]['sync_lines']:
                flag = True
                FINANCIAL_DOCUMENTS[context['type']]['sync_lines'] = False

            obj = pool.browse(cr, uid, finance_document_id, context=context)
            if obj.type == 'check_income_receipt':
                context['type'] = 'check'
                for child_id in children_ids:
                    pool.document_reviewed(cr, uid, child_id,
                                               context=context)
            context['type'] = 'check_income_receipt'
            pool.write(cr, uid, children_ids, {'parent_id': False},
                                                            context=context)
            pool_cash = self.pool.get('df.cash.document')
            cash_ids = pool_cash.search(cr, uid, [('document_id', '=',
                                                     finance_document_id)],
                                                              context=context)
            children_cash_ids = pool_cash.search(cr, uid,
                                                 [('parent_cash_id', 'in',
                                                                    cash_ids)],
                                                              context=context)
            pool_cash.write(cr, uid, children_cash_ids,
                                                {'parent_cash_id': False},
                                                            context=context)
        res = super(df_change_state_step_extension, self).\
                        save_state_information(cr, uid, ids, context=context)
        if flag:
            FINANCIAL_DOCUMENTS[context['type']]['sync_lines'] = True
        return res

df_change_state_step_extension()
