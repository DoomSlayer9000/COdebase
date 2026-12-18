# -*- coding: utf-8 -*-
import re
from tools.translate import _
from osv import osv, fields
from datetime import datetime
from lxml import etree

AVAILABLE_STATES = []
DATE_FORMAT = '%Y-%M-%d'


class df_bank_account(osv.osv):
    '''Nomenclature Bank Account'''
    _name = 'res.partner.bank'
    _inherit = 'res.partner.bank'
    _parent_store = True
    _order = 'id'

    def _function_balance_bank_available(self, cr, uid, ids, name, args,
                                         context=None):
        if not ids:
            return {}
        result = {}
#        balance_child = 0
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
#            result[obj.id] = 0.0
#            if obj.child_ids:
#                for obj1 in objs:
#                    if obj1.parent_id.id == obj.id:
#                        balance_child += obj1.open_balance_bank
#                result[obj.id] = obj.current_balance_bank
#            else:
            result[obj.id] = obj.current_balance_bank or obj.open_balance_bank
        return result

    def _get_partner_companies(self, cr, uid, ids, field, args, context):
        result = {}
        company_ids = self.pool.get('res.company').search(cr, uid, [],
                                     context=context)
        company_list = self.pool.get('res.company').browse(cr, uid,
                                                company_ids, context=context)
        response = str([obj.partner_id.id for obj in company_list])
        for obj in self.browse(cr, uid, ids, context=context):
            result[obj.id] = response
        return result

    def _default_partner_companies(self, cr, uid, context):
        company_ids = self.pool.get('res.company').search(cr, uid, [],
                                     context=context)
        company_list = self.pool.get('res.company').browse(cr, uid,
                                                company_ids, context=context)
        return str([obj.partner_id.id for obj in company_list])

    def _get_descendants(self, cr, uid, ids, prop, unknow_none,
                         context=None):
        result = {}
        for account in self.browse(cr, uid, ids, context=context):
            result[account.id] = self.search(cr, uid, [
                                ('parent_left', '>', account.parent_left),
                                ('parent_right', '<', account.parent_right)],
                                     context=context)
        return result

    _columns = {
        'parent_left': fields.integer('Parent Left', select=True),
        'parent_right': fields.integer('Parent Right', select=True),
        'bank':
            fields.many2one('res.bank', 'Bank', required=True,
                             help="Bank at which the account belongs."),
        'acc_number':
            fields.char('Account number', size=64, required=True,
                        help="Numeric code."),
        'parent_id':
            fields.many2one('res.partner.bank', 'Parent account',
                        select=True, domain="[('parent_id','=',\
                        parent_id)]", ondelete='cascade',
                         help="Parent account."),
        'child_ids':
            fields.one2many('res.partner.bank', 'parent_id',
                             help="Subaccounts."),
        'descendants':
                fields.function(_get_descendants, type='text',
                                        string="Descendants",
                                         help="Descendants."),
        'open_date':
            fields.date('Opening date', help="Opening date."),
        'due_date':
            fields.date('Due date', help="Due date."),
        'cause_closure':
            fields.char('Cause of closure', size=128,
                        help="Cause of closure."),
        'subject':
            fields.text('Subject', size=255,  help="Subject."),
        'denomination':
            fields.char('Denomination', size=128, select=True,
                        help="Short description of the bank account."),
        'currency':
            fields.many2one('res.currency', 'Currency', select=True,
                             help="Currency."),
        'close_account':
            fields.boolean('Closed account'),
        'open_balance_bank':
            fields.float('Opening balance bank', help="Opening balance bank."),
        'balance_bank_available':
            fields.function(_function_balance_bank_available,
                        string='Balance bank available', readonly=True,
                        type='float', help="Balance bank available."),
        'current_balance_bank':
            fields.float('Current balance bank', help="Current balance bank."),
        'open_balance_book':
            fields.float('Opening balance book', help="Opening balance book."),
        'finish_balance_book':
            fields.float('Finish balance book', help="Finish balance book."),
        'first_state_account_date':
            fields.date('First state account date',
                         help="First state account date."),
        'active':
            fields.boolean('Active', help="Active."),
        'default_for_currency':
            fields.boolean('Default for Currency',
                           help="Specifies whether to take this account as "
                           "the default for reports."),
        'blockaded_statement':
            fields.boolean('Blocked for the latest account state',
                        required=False, readonly=False,
                        help="Blocked for the latest account state."),
        'last_state_account_date':
            fields.date('Last state account date',
                         help="Last state account date."),
        'state_account_bank':
            fields.selection(AVAILABLE_STATES, 'State', select=True,
             help='The bank account state'),
        'holder':
            fields.char('Holder', size=64, required=False, readonly=False,
                        help="Name complete of the bank account."),
        'state':
            fields.many2one('res.partner.bank.type', 'Bank account type',
                            change_default=True,
                            help="Clasification of the bank account. "
                            "Ex: Currents operations, Inversions, Reserve."),
        'create_date': fields.datetime(_('Creation Date'), readonly=True,
                                        help="Creation Date."),
        'company_list': fields.function(_get_partner_companies, type='char',
                                                size=255, method=True),
        'bank_bic': fields.char('Bank Identifier Code', size=16,
                                help="Sequence of alphanumeric characters "
                                "with a fixed size that depends on the "
                                "country, and a maximum of 34 characters."),
    }

    def default_get(self, cr, uid, fields, context=None):
        res = super(df_bank_account, self).default_get(cr, uid, fields,
                                                     context=context)
        res['active'] = True
        return res

    _defaults = {
        'state_account_bank': lambda * a: 'draft',
        'open_balance_bank': lambda * a: 0.00,
        'company_list': _default_partner_companies
    }

    def onchange_check_code(self, cr, uid, ids, acc_number):
        if acc_number != False:
            if re.match("^[0-9\\-]+$", acc_number) == None:
                raise osv.except_osv('Warning', 'Only numbers')

    def onchange_check_iban(self, cr, uid, ids, bank_bic):
            if bank_bic != False:
                if re.match("^([0-9a-zA-Z ]){0,34}$", bank_bic) == None:
                    raise osv.except_osv('Warning', 'The IBAN Codico must \
                    have 0 or 34 characters.')

    def check_iban_code(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.bank_bic != False:
            if re.match("^([0-9a-zA-Z ]){0,34}$", obj.bank_bic) == None:
                return False
            else:
                return True
        else:
            return True

    def onchange_parent_assigning_data(self, cr, uid, ids, parent_id,
                                     context=None):
        if parent_id:
            objs = self.browse(cr, uid, [parent_id], context=context)
            for obj in objs:
                state = obj.state.id
                code = obj.acc_number
                state = obj.state.id
                bank = obj.bank.id
                currency = obj.currency.id
                partner_id = obj.partner_id.id
                open_date = obj.open_date
                return {'value': {'state': state,
                                'currency': currency,
                                'bank': bank,
                                'partner_id': partner_id,
                                'open_date': open_date,
                                'acc_number': str(code)}}
        return {}

    def onchange_open_date(self, cr, uid, ids, bank_id, context=None):
        dic = {}
        bank_search = self.pool.get('res.bank').search(cr, uid,
                                                       [('id', '=', bank_id)])
        bank = self.pool.get('res.bank').browse(cr, uid, bank_search,
                                                context=context)
        bank_date = bank[0].active_date
        dic['value'] = {'open_date': bank_date}
        return dic

    def onchange_close_account(self, cr, uid, ids, due_date, cause_closure,
                               context=None):
        dic = {}
        dic['value'] = {'due_date': None, 'cause_closure': None}
        return dic

    _sql_constraints = [
#                        ('holder_uniq',
#                         'unique (holder)',
#                         'The holder must be unique!.'),
                        ('denomination_uniq',
                         'unique (denomination)',
                         'The denomination must be unique!.'),
                        ('acc_number_uniq',
                         'unique (acc_number)',
                         'The account number must be unique!.'),
                        ('IBAN_Code_uniq',
                         'unique (bank_bic)',
                         'The IBAN code must be unique!.'), ]

    def copy(self, cr, uid, ids, default=None, context=None):
        account = self.browse(cr, uid, ids, context=context)
        if not default:
            default = {}
            default = default.copy()
            default.update({
                        'acc_number': account['acc_number'],
                        'holder': account['holder'] + '(copia)',
                        'denomination': account['denomination'] + '(copia)',
                        'state': str(account['state'].id),
                        'currency': str(account['currency'].id),
                        'bank': str(account['bank'].id),
                        'partner_id': str(account['partner_id'].id),
                        'child_ids': False})
        return super(df_bank_account, self).copy(cr, uid, id, default, context)

    def unlink(self, cr, uid, ids, context=None):
        for account in self.browse(cr, uid, ids, context=context):
            if account.child_ids:
                raise osv.except_osv(_("Warning"),
                         _("You can not delete this account because it has "
                           "associated sub-accounts"))
        return super(df_bank_account, self).unlink(cr, uid, ids, context)

    def read(self, cr, user, ids, fields=None, context=None,
             load='_classic_read'):
        res = super(df_bank_account, self).read(cr, user, ids, fields, context,
                                             load)
        return res

    def name_get(self, cr, uid, ids, context=None):
        result = []
        if ids:
            for parent in self.browse(cr, uid, ids, context):
                result.append((parent.id, (parent.acc_number and\
                                         (parent.acc_number + ' - ') or '')\
                             + parent.currency.name + ' - '\
                              + parent.denomination))
            return result
        else:
            return result

    def name_search(self, cr, user, name, args=None, operator='ilike',
                                                    context=None, limit=10000):
        if context is None:
            context = {}
        if not args:
            args = []
        ids = []
        if name:
            ids = self.search(cr, user, args + ['|',
                                            ('acc_number', operator, name),
                                            ('denomination', operator, name),
                                            ], context=context, limit=limit)
        else:
            ids = self.search(cr, user, args, context=context, limit=limit)
        return self.name_get(cr, user, ids, context=context)

    def get_fields(self, cr, uid, fields=None, context=None):
        res = super(df_bank_account, self).get_fields(cr, uid, fields, context)
        return res

    def parent_data(self, cr, uid, parent_id, context=None):
        obj = self.browse(cr, uid, parent_id, context=context)
        return obj

    def create(self, cr, uid, values, context={}):
        ids = []
        if values['journal_id']:
            journal_obj =  self.pool.get('account.journal').browse(cr, uid,
                                                          values['journal_id'],
                                                          context=context)
            accoun_account_obj =  self.pool.get('account.account').browse(cr, uid,
                                                          journal_obj.default_debit_account_id.id,
                                                          context=context)
            if accoun_account_obj.nature == "debitor":
                values['open_balance_book'] = accoun_account_obj.balance          
        if 'current_balance_bank' in values and 'parent_id' in values:
            if values['parent_id'] != False:
                current_balance_bank = values['current_balance_bank']
                account_ids = self.search(cr, uid, [('parent_id', '=',
                                                       values['parent_id'])])
                account_parhent_id = self.search(cr, uid, [('id', '=',
                                                       values['parent_id'])])
                account_objs = self.browse(cr, uid, account_ids,
                                           context=context)
                account_parhent_obj = self.browse(cr, uid, account_parhent_id,
                                                   context=context)
                if account_objs and account_parhent_obj:
                    account_parhent_obj = account_parhent_obj[0]
                    sum_ = 0
                    for aux in account_objs:
                        sum_ += aux.current_balance_bank
                    if sum_ + current_balance_bank > account_parhent_obj.\
                                                        current_balance_bank:
                        raise osv.except_osv("Warning",
                                         'the sum of the balances available in\
                                          the sub must be less or equal to the\
                                           available balance of your account\
                                            father.')

        if context.get('companies', False) and values.get('partner_id', False):
            company_id = self.pool.get('res.company').search(cr, uid,
                            [('partner_id', '=', values['partner_id'])],
                             context=context)
            if company_id:
                values['company_id'] = company_id[0]
        parent_id = values.get('parent_id', False)
        open_date = values.get('open_date', False)
        open_balance_bank = values.get('open_balance_bank', False)
        if not open_date:
            if 'bank' in values:
                res_bank = self.pool.get('res.bank').browse(cr, uid,
                                                          values['bank'],
                                                          context=context)
                values['open_date'] = res_bank.active_date
        if  values.get('close_account', False):
            if values['close_account'] == True:
                dic = {'active': False}
                values.update(dic)
        balance_sum_child = 0
        if parent_id:
            parent_obj = self.parent_data(cr, uid, parent_id, context)
            add_dic = {'state': parent_obj.state.id, 'currency': \
                    parent_obj.currency.id, 'bank': parent_obj.bank.id,
                    'partner_id': parent_obj.partner_id.id}
            acc_number = parent_obj.acc_number
            ids = self.search(cr, uid, [('parent_id', '=',
                                         parent_id)], context=context)
            objects = self.browse(cr, uid, ids, context=context)
            for obj in objects:
                if(obj.parent_id.id == parent_id):
                    balance_sum_child += obj.open_balance_bank

            objs = self.browse(cr, uid, [parent_id], context=context)
            for obj in objs:
                parent_open_balance_bank = obj.open_balance_bank
                parent_open_date = obj.open_date
            available_balance = parent_open_balance_bank - balance_sum_child
            if     (open_balance_bank > (available_balance)):
                raise osv.except_osv("Warning",
                                     'Beginning balance of this \
                sub-account can not be bigger than the opening balance of your\
                 parent account( account number ' + acc_number + ') which is $'
                 + str(parent_open_balance_bank) + ' which are only available \
                 $' + str(available_balance) + ' .')
            else:
                var = str(open_date)
                if(datetime.strptime(var, DATE_FORMAT) < \
                datetime.strptime(parent_open_date, DATE_FORMAT)):
                    raise osv.except_osv("Warning", 'The opening date of the \
                    sub-account can not be bigger than the opening date of \
                    your account father( account number ' + acc_number + ') \
                     open the  ' + parent_open_date + '.')

            values.update(add_dic)
            return super(df_bank_account, self).create(cr, uid, values,
                                                    context)
        else:
            return super(df_bank_account, self).create(cr, uid, values,
                                                     context)
    


    def write(self, cr, uid, ids, vals, context={}):
        if isinstance(ids, (int, long)):
            ids = [ids]
        if 'current_balance_bank' in vals:
            current_balance_bank = vals['current_balance_bank']
            if ids:
                account_act = self.browse(cr, uid, ids[0], context=context)
                if account_act.parent_id:
                    account_ids = self.search(cr, uid, [
                                ('parent_id', '=', account_act.parent_id.id),
                                ('id', '!=', account_act.id),
                                ('id', '!=', account_act.parent_id.id)])
                    account_parhent_id = self.search(cr, uid,
                                     [('id', '=', account_act.parent_id.id)])
                    account_objs = self.browse(cr, uid, account_ids,
                                               context=context)
                    account_parhent_obj = self.browse(cr, uid,
                                          account_parhent_id, context=context)
                    if account_objs and account_parhent_obj:
                        account_parhent_obj = account_parhent_obj[0]
                        sum_ = 0
                        for aux in account_objs:
                            sum_ += aux.current_balance_bank
                        if sum_ + current_balance_bank > account_parhent_obj.\
                                                        current_balance_bank:
                            raise osv.except_osv("Warning",
                                         'the sum of the balances available in\
                                          the sub must be less or equal to the\
                                           available balance of your account\
                                                father.')
        if context.get('companies', False) and vals.get('partner_id', False):
            company_id = self.search(cr, uid,
                            [('partner_id', '=', vals['partner_id'])],
                             context=context)
            if company_id:
                vals['company_id'] = company_id[0]
        if  vals.get('close_account', False):
            if vals['close_account'] == True:
                dic = {'active': False}
                vals.update(dic)
        open_date = vals.get('open_date', False)
        if not open_date:
            if 'bank' in vals:
                res_bank = self.pool.get('res.bank').browse(cr, uid,
                                                          vals['bank'],
                                                          context=context)
                vals['open_date'] = res_bank.active_date
        if  vals.get('parent_id', False):
            parent_id = vals['parent_id']
            parent_obj = self.parent_data(cr, uid, parent_id, context)
            add_dic = {'state': parent_obj.state.id, 'currency': \
                    parent_obj.currency.id, 'bank': parent_obj.bank.id, \
                    'partner_id': parent_obj.partner_id.id}
            edited_account_id = ids[0]
            edited_account = self.browse(cr, uid, edited_account_id,
                                        context=context)
            if  vals.get('open_balance_bank', False):
                open_balance_bank = vals['open_balance_bank']
                balance_sum_child = 0
                ids1 = self.search(cr, uid, [('parent_id', '=',
                                            parent_id)], context=context)
                objects = self.browse(cr, uid, ids1, context=context)
                for obj1 in objects:
                    if(obj1.parent_id.id == parent_id):
                        balance_sum_child += obj1.open_balance_bank
                available_balance = parent_obj.open_balance_bank - \
                                    balance_sum_child
                if     (open_balance_bank > (available_balance)):
                    raise osv.except_osv('Warning', 'Beginning balance of \
                    this sub can not be bigger than the opening balance of \
                    your parent account(account number ' \
                    + parent_obj.acc_number + ') which is $' + \
                    str(parent_obj.open_balance_bank) + ' which are only \
                    available  $' + str(available_balance) + ' .')
            else:
                open_balance_bank = edited_account.open_balance_bank
                balance_sum_child = 0
                ids2 = self.search(cr, uid, [('parent_id', '=',
                                            parent_id)], context=context)
                objects = self.browse(cr, uid, ids2, context=context)
                for obj1 in objects:
                    if(obj1.parent_id.id == parent_id):
                        balance_sum_child += obj1.open_balance_bank
                available_balance = parent_obj.open_balance_bank - \
                                     balance_sum_child
                if     (open_balance_bank > (available_balance)):
                    raise osv.except_osv('Warning', 'Beginning balance of \
                    this sub can not be bigger than the opening balance of \
                    your parent account(account number  ' + \
                    parent_obj.acc_number + ') which is $' + \
                    str(parent_obj.open_balance_bank) + \
                    ' which are only available  $' + str(available_balance) + \
                                                                        ' .')
            if  vals.get('open_date', False):
                open_date = vals['open_date']
                if(datetime.strptime(open_date, DATE_FORMAT) < \
                datetime.strptime(parent_obj.open_date, DATE_FORMAT)):
                    raise osv.except_osv('Warning', 'The opening date of the \
                    subaccount can not be bigger than the opening date of \
                    your account father( account number ' + \
                    parent_obj.acc_number + ')  open the  ' + \
                                                    parent_obj.open_date + '.')

            vals.update(add_dic)
            return super(df_bank_account, self).write(cr, uid, ids, vals,
                                                     context)
        else:
            return super(df_bank_account, self).write(cr, uid, ids, vals,
                                                     context)

    def _check_bank_date_range(self, cr, uid, ids, context=None):
        for bank in self.read(cr, uid, ids, ['open_date', 'bank'],
                            context=context):
            bank_open_date = self.pool.get('res.bank').browse(cr, uid,
                                        bank['bank'][0], context).active_date
            if  bank['open_date'] < bank_open_date:
                return False
        return True

    def _check_date_range(self, cr, uid, ids, context=None):
        for bank in self.read(cr, uid, ids, ['open_date', 'due_date'],
                            context=context):
            if bank['open_date'] and bank['due_date'] and bank['open_date'] > \
            bank['due_date']:
                return False
        return True

    def checkacc_number(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.acc_number != False:
            if re.match("^[0-9]+$", obj.acc_number) == None:
                return False
            else:
                return True

    def _check_open_date(self, cr, uid, ids, context=None):
        for bank in self.read(cr, uid, ids, ['open_date', 'due_date'],
                             context=context):
            if bank['due_date'] and not bank['open_date']:
                return False
        return True

    def _check_cause(self, cr, uid, ids, context=None):
        for bank in self.read(cr, uid, ids, ['cause_closure', 'due_date'],
                             context=context):
            if bank['cause_closure'] and not bank['due_date']:
                return False
        return True

    def validate_cause_closure(self, cr, uid, _, due_date, cause_closure,
                            context=None):
        """
        En prueba
        """
        if due_date:
            return {'value': {'cause_closure': cause_closure},
                    'attrs': {'readonly': True}}
        return {'value': {'cause_closure': cause_closure},
                'attrs': {'readonly': False}}

    def _default_for_currency(self, cr, uid, ids, context={}):
        for bank in self.read(cr, uid, ids, ['currency', 'partner_id',
                            'default_for_currency'], context=context):
            if bank['default_for_currency']:
                current_default = self.search(cr, uid,
                                [('id', 'not in', ids),
                                 ('partner_id', '=', bank['partner_id'][0]),
                                 ('currency', '=', bank['currency'][0]),
                                 ('default_for_currency', '=', True),
                                 ], context=context)
                self.write(cr, uid, current_default,
                           {'default_for_currency': False}, context=context)
        return True

    _constraints = [
                    (_check_bank_date_range,
                     "Error! The open date can not be before than the "
                     "bank agency active date.",
                     ['open_date', 'bank']),
                    (_check_date_range,
                     "Error! The open date can not be later than due date.",
                     ['open_date', 'due_date']),
                    (_check_open_date,
                     'Error! You have not set an opening date.',
                     ['open_date', 'due_date']),
                    (checkacc_number,
                     'The code can only be formed by numbers.',
                     ['acc_number']),
                    (_check_cause,
                     "Error! Unable to save the cause of closure because "
                        "you have not set a due date.",
                    ['cause_closure']),
                    (check_iban_code,
                     'The IBAN code must be unique!.',
                     ['bank_bic']),
                    (_default_for_currency,
                     'Error.',
                     ['default_for_currency']),
     ]

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                        context=None, toolbar=False, submenu=False):
        result = super(df_bank_account, self).fields_view_get(cr, uid,
                                view_id, view_type, context=context,
                                    toolbar=toolbar, submenu=submenu)
        if context == None:
            context = {}
        if view_type in ['form']:
            domain = ""
            if context.get('companies', False):
                domain = "[('id', 'in', eval(company_list))]"
            elif context.get('customer', False) and\
                                        context.get('supplier', False):
                domain = "['|',('customer', '=', 1),('supplier', '=', 1)]"
            elif context.get('customer', False):
                domain = "[('customer', '=', 1)]"
            elif context.get('supplier', False):
                domain = "[('supplier', '=', 1)]"
            doc = etree.XML(result['arch'])
            node = doc.xpath("//field[@name='partner_id']")[0]
            node.set('domain', domain)
            #node1 = doc.xpath("//field[@name='journal_id']")[0]
            # domain1 = "[('type', '=', 'bank'),\
                        # ('default_credit_account_id', '!=', False),\
                        # ('default_debit_account_id', '!=', False)]"
            # node1.set('domain', domain1)
            result['arch'] = etree.tostring(doc)
        return result

df_bank_account()


class df_finance_bank_account_states(df_bank_account):
    df_bank_account._columns['state_account_bank'].selection.extend([
     ('draft', 'Draft'),
     ('process', 'Process'),
     ('open', 'Open'),
    ('closed', 'Closed')])

    def bank_account_state_draft(self, cr, uid, ids):
        self.write(cr, uid, ids, {'state_account_bank': 'draft'})
        return True

    def bank_account_state_process(self, cr, uid, ids):
        self.write(cr, uid, ids, {'state_account_bank': 'process'})
        return True

    def bank_account_state_open(self, cr, uid, ids):
        self.write(cr, uid, ids, {'state_account_bank': 'open'})
        return True

    def bank_account_state_closed(self, cr, uid, ids):
        self.write(cr, uid, ids, {'state_account_bank': 'closed'})
        return True

df_finance_bank_account_states()
