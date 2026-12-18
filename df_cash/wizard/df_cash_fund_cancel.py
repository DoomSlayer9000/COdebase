# -*-coding:utf-8-*-

from osv import osv, fields
from tools.translate import _
from openerp.addons.df_finance.df_finance_document import FINANCIAL_DOCUMENTS


class df_cash_fund_cancel(osv.osv_memory):

    _name = 'df.cash.fund.cancel'

    _columns = {
                'company_bank_account_id':
                    fields.many2one('res.partner.bank',
                                    'Company Bank account',
                                    required=True,
                                    help="My company bank account"),
                'type_id':
                    fields.many2one('df.finance.document.category',
                                    'Category document',
                                    required=True,
                                    help="Category of the document"),
                'emission_date':
                    fields.date('Emission', required=True,
                                help="Emission date of document"),
                'deposit_date':
                    fields.date('Deposit date',
                            required=True,
                            help="Date on which the deposit is "
                            "made at the bank"),
                'bank_slip':
                    fields.char('Bank slip', size=64,
                                required=True,
                            help="Number of the deposit (bank slip) issued by "
                            "the bank when you make a deposit."),
#                'concept_id':
#                    fields.many2one('df.concept', 'Operation', required=True),
                'indicator_id':
                    fields.many2one('df.indicator', 'Indicator', select="1",
                                    domain="[('type', '=', 'normal')]",
                                    required=True,
                                    help="Financial indicator of the line"),
                'analytic_id':
                    fields.many2one('account.analytic.account',
                                    'Analytic Account',
                                    domain="[('type', '=', 'normal')]",
                                    help="Relation with the Analytic Account"),
                'received_by':
                    fields.reference('Received by',
                                     [
                                      ('res.users', 'User'),
                                      ('res.partner.address',
                                       'Contact')],
                                     size=128,
                                     required=True,
                                     help="Person who receives the document"),
                'delivered_by':
                    fields.reference('Delivered by',
                                     [
                                      ('res.users', 'User'),
                                      ('res.partner.address',
                                       'Contact')], size=128,
                                     required=True,
                                     help="Person delivering the document"),
                'reduce_fund':
                    fields.float('Reduce fund',
                                help='Amount a reduce fund.'),
                'company_id':
                    fields.many2one('res.company', 'Company', invisible=True,
                                    help="My company"),
                }

    _defaults = {
                 'company_id': lambda s, cr, uid,
                            c: s.pool.get('res.company').\
                                _company_default_get(cr, uid,
                                                     'df_cash_fund_cancel',
                                                     context=c),
        }

    _constraints = []

    def open_data_deposit(self, cr, uid, ids, fund_type_id, current_balance,
                                                  reduce_fund, context=None):
        if context is None:
            context = {}
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_cash',
                                        'df_cash_fund_cancel_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id
        value = {
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.cash.fund.cancel',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'fund_type_id': fund_type_id,
                            'amount': current_balance,
                            'reduce_fund': reduce_fund}
           }
        return value

    def save_deposit_information(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        fund_type_id = context['fund_type_id']

        obj = self.browse(cr, uid, ids[0], context=context)
        deposit_record = {}
        if context['reduce_fund']:
            if obj.reduce_fund > context['amount']:
                raise osv.except_osv(_('Error'), _('The reduce amount can '
                              'not be less than the current balance.'))
            amount = obj.reduce_fund
        else:
            amount = context['amount']
        deposit_record['company_bank_account_id'] = \
                                            obj.company_bank_account_id.id
        deposit_record['type_id'] = obj.type_id.id
        deposit_record['emission_date'] = obj.emission_date
        deposit_record['fund_type_id'] = fund_type_id
        deposit_record['deposit_date'] = obj.deposit_date
        deposit_record['bank_slip'] = obj.bank_slip
        deposit_record['received_by'] = obj.received_by._table_name + "," +\
                                                        str(obj.received_by.id)
        deposit_record['delivered_by'] = obj.delivered_by._table_name + "," +\
                                                       str(obj.delivered_by.id)
        line_ids = [[0, False, {'concept_id': False,
                    'indicator_id': obj.indicator_id.id,
                    'analytic_id': obj.analytic_id.id,
                    'amount': amount}]]
        deposit_record['line_ids'] = line_ids
        deposit_record['fund_cancel'] = True

        #Creando el deposito de efectivo y diciendole que no sincronice
        FINANCIAL_DOCUMENTS['cash_deposit']['sync_lines'] = False
        cash_document_id = self.pool.get('df.cash.document').create(cr, uid,
                                               deposit_record, context=context)
        #Poniendo el deposito pendiente por depositar
        context.update({'type': 'cash_deposit'})
        self.pool.get('df.cash.document'). \
                                doc_pend_deposit(cr, uid, [cash_document_id],
                                                            context=context)
        #Poniendo el deposito en estado depositado y contalizando
        #en la transicion
        self.pool.get('df.cash.document'). \
                                    doc_deposit(cr, uid, [cash_document_id],
                                                            context=context)
        if not context['reduce_fund']:
            #Reembolsando y depositando los doc que estaban pendientes
            cash_document_table = self.pool.get('df.cash.document')
            cash_document_ids = cash_document_table.search(cr, uid,
                                    ['&', ('fund_type_id', '=', fund_type_id),
                                    '|', '&', ('state', '=', 'pend_deposit'),
                                      ('type', 'in', ['cash_income_receipt',
                                                  'check_income_receipt']),
                                '|', '&', ('state', '=', 'pend_reimbursement'),
                                      ('type', '=', 'petty_payment_voucher'),
                                     '&', ('state', '=', 'liquidated'),
                                ('type', '=', 'advanced_traveler_payment')])
            for cash_document in cash_document_table.browse(cr, uid,
                                                           cash_document_ids,
                                                              context=context):
                if cash_document.type in ['cash_income_receipt',
                                                    'check_income_receipt']:
                    cash_document_table.write(cr, uid, [cash_document.id],
                                            {'deposit_date': obj.deposit_date,
                                                'bank_slip': obj.bank_slip},
                                                             context=context)
                    cash_document_table.doc_deposit(cr, uid,
                                                    [cash_document.id],
                                                              context=context)
                elif cash_document.type in ['petty_payment_voucher',
                                                'advanced_traveler_payment']:
                    cash_document_table.doc_reimbursement(cr, uid,
                                                          [cash_document.id],
                                                              context=context)
            #Cancelando el fondo y poniendo en 0 el monto aprobado
            self.pool.get('df.cash.fund'). \
                        write(cr, uid, [fund_type_id],
                                            {'fund_state': 'cancelled',
                                                    'approved_amount': 0.00},
                                                             context=context)
        else:
            #Reduciendo el monto aprobado del fondo
            cash_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                                                [fund_type_id],
                                                              context=context)
            approved_amount = cash_fund[0].approved_amount - amount
            self.pool.get('df.cash.fund'). \
                        write(cr, uid, [fund_type_id],
                                          {'approved_amount': approved_amount},
                                                             context=context)
        #Poniendo el deposito a que sincronice que es su forma original
        FINANCIAL_DOCUMENTS['cash_deposit']['sync_lines'] = True

        return {'type': 'ir.actions.act_window_close'}

    def onchange_company_data(self, cr, uid, ids, company_id, context=None):
        domain = []
        if context is None:
            context = {}
        if company_id:
            company_obj = self.pool.get('res.company').browse(cr, uid,
                                                          company_id,
                                                          context=context)
            comp_bank_account_ids = self.pool.get('res.partner.bank').\
                        search(cr, uid, [('partner_id', '=',
                                          company_obj.partner_id.id)],
                                                            context=context)
            domain.append(('id', 'in', comp_bank_account_ids))
        return {'domain': {'company_bank_account_id': domain}}

    def onchange_company_bank_account(self, cr, uid, ids, company_id,
                                            company_bank_account_id,
                                                            context=None):
        res = {}
        if context is None:
            context = {}
        if company_bank_account_id:
            obj = self.pool.get('res.partner.bank').browse(cr, uid,
                                                    company_bank_account_id,
                                                              context=context)
            company_obj = self.pool.get('res.company').browse(cr, uid,
                                                          company_id,
                                                          context=context)
            if obj.partner_id.id != company_obj.partner_id.id:
                res['company_bank_account_id'] = None
        return {'value': res}

df_cash_fund_cancel()
