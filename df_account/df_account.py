# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################


from osv import osv, fields
from tools.translate import _
import decimal_precision as dp
import tools
import re
import netsvc


class df_account_account(osv.osv):
    """
    Class purpose:
        - Solution accounting class accounts of the Company 'Desoft', by extension
          class that inherits from the class of original bills 'OpenERP'. Add the
          attribute to the nature of the accounts, important to know the meaning 
          of the account balances.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Account of OpenERP.

    Inherited model:
        - account.account

    Model Fields:
        - code: { type: (char), help: (Code concatenated with parents) }
        
        - user_code: { type: (char), help: (Account Code by level) }
        
        - nature: { type: (selection), help: (This attribute is reflected as such natures can have accounts) }
        
        - type: { type: (selection), help: (The 'Internal Type' is used for features available on
                                            different types of accounts) }
         
         - format_id: { type: (many2one), help: (Account Format) }
         
         - parent_id: { type: (many2one), help: (Account Parent) }
         
         - child_parent_ids: { type: (one2many), help: (Account Children) }
         
         - child_id: { type: (function), help: (Child Accounts) }
         
         - account_move_line_ids: { type: (one2many), help: (Operation Entries) }
         
         - balance_post: { type: (function), help: (Post Balance) }
         
         - balance: { type: (function), help: (Balance) }
         
         - credit: { type: (function), help: (Credit) }
         
         - debit: { type: (function), help: (Debit) }
         
         - foreign_balance: { type: (function), help: (Total amount (in Secondary currency) 
                                                       for transactions held in secondary
                                                       currency for this account) }
         
         adjusted_balance: { type: (function), help: (Total amount (in Company currency)
                                                      for transactions held in secondary
                                                      currency for this account) }
         
         - without_balance: { type: (function), help: (This field : configure the mixed nature 
                                                       accounts to use them with or without
                                                       balance at periods close.) }

    Restrictions:
        - _check_account_type: (You can not select an account type with a deferral method
                                different of "Unreconciled" for accounts with internal type "Payable/Receivable")

    Related Views:
        - df_view_account_form_inherit: {type : (form), inherit_id : (account.view_account_form), redefinition_type: (replace, after, before) }

        - df_view_account_list: {type : (tree), inherit_id : (account.view_account_list), redefinition_type: (after, replace) }

    """
    _name = 'account.account'
    _inherit = 'account.account'
    _description = "Desoft account solution for Cuba companies"

    def __compute(self, cr, uid, ids, field_names, arg=None, context=None,
                  query='', query_params=()):
        '''
        Function __compute: This function compute the balance, debit and/or credit for the provided
                            account ids
        @param field_names: the fields to compute (a list of any of
                            'balance', 'debit' and 'credit')
        @param arg: unused fields.function stuff
        @param query: additional query filter (as a string)
        @param query_params: parameters for the provided query string
                            (__compute will handle their escaping) as a
                            tuple
        @return: Returns a disc with the balance, debit and/or credit for the provided
                account ids
                type: disc
        '''
        mapping = {
            'balance': "COALESCE(SUM(l.debit),0) - COALESCE(SUM(l.credit), 0) as balance",
            'debit': "COALESCE(SUM(l.debit), 0) as debit",
            'credit': "COALESCE(SUM(l.credit), 0) as credit",
            # by convention, foreign_balance is 0 when the account has no secondary currency, because the amounts may be in different currencies
            'foreign_balance': "(SELECT CASE WHEN currency_id IS NULL THEN 0 ELSE COALESCE(SUM(l.amount_currency), 0) END FROM account_account WHERE id IN (l.account_id)) as foreign_balance",
        }
        #Para el campo que representa el balance de los asientos asentados
        mapping_balance_post = {
                                'balance_post': "COALESCE(SUM(l.debit),0) - COALESCE(SUM(l.credit), 0) as balance_post",
                                }
        #get all the necessary accounts
        children_and_consolidated = self._get_children_and_consol(cr, uid, ids,
                                                            context=context)
        #compute for each account the balance/debit/credit from the move lines
        accounts = {}
        res = {}
        null_result = dict((fn, 0.0) for fn in field_names)
        if children_and_consolidated:
            aml_query = self.pool.get('account.move.line')._query_get(cr, uid,
                                                            context=context)

            wheres = [""]
            if query.strip():
                wheres.append(query.strip())
            if aml_query.strip():
                wheres.append(aml_query.strip())
            filters = " AND ".join(wheres)
            self.logger.notifyChannel('addons.' + self._name, netsvc.LOG_DEBUG,
                                      'Filters: %s' % filters)
            # IN might not work ideally in case there are too many
            # children_and_consolidated, in that case join on a
            # values() e.g.:
            # SELECT l.account_id as id FROM account_move_line l
            # INNER JOIN (VALUES (id1), (id2), (id3), ...) AS tmp (id)
            # ON l.account_id = tmp.id
            # or make _get_children_and_consol return a query and join on that
            request = ("SELECT l.account_id as id, " +\
                       ', '.join(mapping.values()) +
                       " FROM account_move_line l" \
                       " INNER JOIN account_move m on (m.id=l.move_id)" \
                       " WHERE l.account_id IN %s " \
                            + filters +
                       " GROUP BY l.account_id")
            params = (tuple(children_and_consolidated),) + query_params
            cr.execute(request, params)
            self.logger.notifyChannel('addons.' + self._name, netsvc.LOG_DEBUG,
                                      'Status: %s' % cr.statusmessage)

            for res in cr.dictfetchall():
                accounts[res['id']] = res

            #For account balance_post
            request_post = ("SELECT l.account_id as id, " +\
                            ', '.join(mapping_balance_post.values()) +
                            " FROM account_move_line l" \
                            " INNER JOIN account_move m on (m.id=l.move_id)" \
                            " WHERE l.account_id IN %s " \
                                + filters +
                            "AND m.state='posted'"
                            " GROUP BY l.account_id")
            cr.execute(request_post, params)

            for res in cr.dictfetchall():
                accounts[res['id']]['balance_post'] = res['balance_post']

            # consolidate accounts with direct children
            children_and_consolidated.reverse()
            brs = list(self.browse(cr, uid, children_and_consolidated,
                                   context=context))
            sums = {}
            currency_obj = self.pool.get('res.currency')
            while brs:
                current = brs.pop(0)
#                can_compute = True
#                for child in current.child_id:
#                    if child.id not in sums:
#                        can_compute = False
#                        try:
#                            brs.insert(0, brs.pop(brs.index(child)))
#                        except ValueError:
#                            brs.insert(0, child)
#                if can_compute:
                for fn in field_names:
                    sums.setdefault(current.id, {})[fn] = accounts.get(current.id, {}).get(fn, 0.0)
                    for child in current.child_id:
                        if child.company_id.currency_id.id == current.company_id.currency_id.id:
                            sums[current.id][fn] += sums[child.id][fn]
                        else:
                            sums[current.id][fn] += currency_obj.compute(cr, uid, child.company_id.currency_id.id, current.company_id.currency_id.id, sums[child.id][fn], context=context)

                # as we have to relay on values computed before this is calculated separately than previous fields
                if current.currency_id and current.exchange_rate and \
                            ('adjusted_balance' in field_names or 'unrealized_gain_loss' in field_names):
                    # Computing Adjusted Balance and Unrealized Gains and losses
                    # Adjusted Balance = Foreign Balance / Exchange Rate
                    # Unrealized Gains and losses = Adjusted Balance - Balance
                    adj_bal = sums[current.id].get('foreign_balance', 0.0) / current.exchange_rate
                    sums[current.id].update({'adjusted_balance': adj_bal, 'unrealized_gain_loss': adj_bal - sums[current.id].get('balance', 0.0)})

            for id in ids:
                res[id] = sums.get(id, null_result)
        else:
            for id in ids:
                res[id] = null_result
        return res

    def _get_company_format(self, cr, uid, context=None):
        '''
        Function _get_company_format: This Function to show that obtains the company format.
        @return: Returns a record with the company format.
                  type: record
        '''
        cmpny_id = self.pool.get('res.company').\
            _company_default_get(cr, uid, 'account.account', context=context)
        format_id = self.pool.get('df.format').\
            search(cr, uid, [('company_id', '=', cmpny_id)])
        return format_id[0]

    def _get_parent_id(self, cr, uid, context=None):
        '''
        Function _get_parent_id: Function that get the parent_id for defaults 
                                 the chart account of company.
        @return: Returns id of account whit level "0".
                type: integer
        '''
        company_id = self.pool.get('res.company')._company_default_get(cr, uid,
                                        'account.account', context=context)

        res = self.search(cr, uid, [('company_id', '=', company_id),
                                    ('level', '=', 0)], context=context)
        if res:
            return res[0]
        else:
            return 0

    def _get_company_account_format(self, cr, uid, ids, field_name, arg,
                                    context=None):
        '''
        Function _get_company_format: This Function to show that obtains the company format for this account.
        @return: Returns a record with the company format for this account.
                  type: record
        '''
        result = {}
        format_id = self._get_company_format(cr, uid, context=None)
        result[ids[0]] = format_id
        return result

    def _get_node_code_level_init(self, cr, uid, obj_id, cod, aa, bb,
                                  separator, context=None):
        '''
        Function _get_node_code_level_init: Function that get the node
                                           code initial.
        @return: Returns id of the node initial.
                 type: integer
        '''
        format_line_obj = self.pool.get('account.account').browse(cr, uid,
                                                    obj_id, context=context)
        if not format_line_obj.parent_id:
            return cod
        else:
            if cod:
                if obj_id == aa:
                    cod = str(bb) + str(separator) + str(cod)
                else:
                    cod = str(format_line_obj.user_code) + str(separator) + \
                    str(cod)
            else:
                cod = str(format_line_obj.user_code)
            return self._get_node_code_level_init(cr, uid,
                            format_line_obj.parent_id.id, cod, aa, bb,
                            separator, context)

    def _get_child_ids(self, cr, uid, ids, field_name, arg, context=None):
        '''
        Function _get_child_ids: Function that get the nodes child.
        @param obj_id: object id
        @return: Returns ids of the nodes child.
                type: list
        '''
        result = {}
        for record in self.browse(cr, uid, ids, context=context):
            if record.child_parent_ids:
                result[record.id] = [x.id for x in record.child_parent_ids]
            else:
                result[record.id] = []

            if record.child_consol_ids:
                for acc in record.child_consol_ids:
                    if acc.id not in result[record.id]:
                        result[record.id].append(acc.id)

        return result

    def _set_credit_debit(self, cr, uid, account_id, name, value, arg, context=None):
        if context.get('config_invisible', True):
            return True

    _columns = {
        'code': fields.char('Code', size=64, required=True, select=1,
                            readonly=True,
            help="Code concatenated with parents."),
        'user_code': fields.char('Account Code', size=64, required=True,
                                 select=1,
            help="Account Code by level, for example:\n"
            "Level 1: xxx  --> control account\n"
            "level 2: xx   --> currency type\n"
            "level 3: xxxx --> subaccount\n"
            "level 4: xxxx --> analysis\n"
            "level 5: xxxx --> subanalysis\n"
            "level n: xxxx --> others\n"
            ),
        'nature': fields.selection([
            ('creditor', 'Creditor'),
            ('debitor', 'Debitor'),
             ('mixed', 'Mixed'), ], 'Nature Type', required=True,
        help='''
              This attribute is reflected as such natures can have accounts.\n
        'Creditor': Represents the credit obtained by the entity sales of their
        products or services.\n
        'Debitor': Represents the debit incurred by the entity in the course
        of its business.\n
        'Mixed': In certain periods or operations may behave in different
         ways depending on their balance. '''),
        'type': fields.selection([
                    (_('view'), 'View'),
                    (_('other'), 'Regular'),
                    (_('income'), 'Income'),
                    (_('expense'), 'Expense'),
                    (_('receivable'), 'Receivable'),
                    (_('payable'), 'Payable'),
                    (_('liquidity'), 'Liquidity'),
                    (_('consolidation'), 'Consolidation'),
                    (_('result'), 'Result'),
                    (_('closed'), 'Closed'),
                ], 'Internal Type', required=True,
        help="The 'Internal Type' is used for features available on "
            "different types of accounts.\n"
            "View: Can not have journal items.\n"
            "Consolidation: Are accounts that can have children accounts for "
            "multi-company consolidations.\n "
            "Payable/Receivable: Are for partners accounts (for debit/credit "
            "computations).\n "
            "Income: Represents the income obtained by the entity sales of "
            "their products or services. \n"
            "Expense: Represents costs incurred by the entity in the course "
            "of its business. \n"
            "Result: Closing accounts nominal accounts. \n"
            "Closed: For depreciated accounts. \n"
            "Regular: Other type. \n"),
        'format_id':
            fields.many2one('df.format', 'Account Format'),
        'parent_id': fields.many2one('account.account', 'Parent',
                        ondelete='cascade', domain=[('type', '=', 'view')]),
        'child_parent_ids': fields.one2many('account.account', 'parent_id',
                                            'Children'),
        'child_id': fields.function(_get_child_ids, type='many2many',
                        relation="account.account", string="Child Accounts"),
        'account_move_line_ids': fields.one2many('account.move.line',
                                'account_id', 'Entries', readonly=True,
                                     states={'draft': [('readonly', False)]}),
        'balance_post': fields.function(__compute, digits_compute=dp.get_precision('Account'), string='Post Balance', multi='balance'),
        'balance': fields.function(__compute, digits_compute=dp.get_precision('Account'), string='Balance', multi='balance'),
        'credit': fields.function(__compute, fnct_inv=_set_credit_debit, digits_compute=dp.get_precision('Account'), string='Credit', multi='balance'),
        'debit': fields.function(__compute, fnct_inv=_set_credit_debit, digits_compute=dp.get_precision('Account'), string='Debit', multi='balance'),
        'foreign_balance': fields.function(__compute, digits_compute=dp.get_precision('Account'), string='Foreign Balance', multi='balance',
                                           help="Total amount (in Secondary currency) for transactions held in secondary currency for this account."),
        'adjusted_balance': fields.function(__compute, digits_compute=dp.get_precision('Account'), string='Adjusted Balance', multi='balance',
                                            help="Total amount (in Company currency) for transactions held in secondary currency for this account."),
        'without_balance': fields.boolean(string='Without balance at periods close',help="This field : configure the mixed nature accounts to use them with or without balance at periods close."),
    }

    _defaults = {
        'parent_id': lambda self, cr, uid, c: self._get_parent_id(cr, uid,
                                                               context=c),
        'without_balance': False,
    }

    def _check_allow_type_change(self, cr, uid, ids, new_type, context=None):
        '''
        Function _check_allow_type_change: Function that checks the
                                          change type account.
        @param new_type: the new type account to change
        @return: Returns whether it meets the change.
                type: boolean
        '''
        group1 = ['payable', 'receivable', 'other', 'income', 'expense',
                  'result', 'liquidity']
        group2 = ['consolidation', 'view']
        line_obj = self.pool.get('account.move.line')
        for account in self.browse(cr, uid, ids, context=context):
            old_type = account.type
            account_ids = self.search(cr, uid, [('id', 'child_of',
                                                 [account.id])])
            if line_obj.search(cr, uid, [('account_id', 'in', account_ids)]):
                #Check for 'Closed' type
                if old_type == 'closed' and new_type != 'closed':
                    raise osv.except_osv(_('Warning !'),
                    _("You cannot change the type of account from 'Closed' o "
                      "any other type which contains journal items!"))
                #Check for change From group1 to group2 and vice versa
                if (old_type in group1 and new_type in group2) \
                or (old_type in group2 and new_type in group1):
                    raise osv.except_osv(_('Warning !'),
                    _("You cannot change the type of account from '%s' to '%s'"
                      " type as it contains journal items!") %
                                         (_(old_type), _(new_type),))

            #Check for change from type of account in the system
            if (old_type in group1 and new_type in group2):
                field_obj_ids = self.pool.get('ir.model.fields').search(cr,
                        uid, [('relation', '=', 'account.account'),
                              ('model', '!=', 'account.account'),
                              ('ttype', '!=', 'one2many')], context=context)
                for field_obj in self.pool.get('ir.model.fields').browse(cr,
                                        uid, field_obj_ids, context=context):
                    name_class = field_obj.model_id.model
                    name_model = field_obj.model_id.name
                    camp_class = field_obj.name
                    mdl = self.pool.get(name_class)
                    fld = mdl._columns[camp_class]
                    obj = []
                    if (name_class == 'account.financial.report'):
                        pass
                    else:
                        if isinstance(fld, fields.property):
                            obj_property = self.pool.get("ir.property").search(cr,
                                                uid, [('value_reference', '=',
                                                  '%s,%d' % (self._name,
                                                             account.id)),
                                                 ('res_id', 'ilike', name_class)],
                                                                context=context)
                            if obj_property:
                                for pro in self.pool.get("ir.property").read(cr,
                                                uid, obj_property, ['res_id'],
                                                context=context):
                                    if {'id': int(pro['res_id'].split(',')[1])}\
                                        not in obj:
                                        obj.append(mdl.read(cr, uid,
                                                int(pro['res_id'].split(',')[1]),
                                                        ['id'], context=context))
                        else:
                            obj = mdl.search(cr, uid,
                                    [(camp_class, '=', account.id)],
                                    context=context)
                    if obj:
                        res = []
                        for exit in obj:
                            res.append(mdl.name_get(cr, uid, [exit])[0][1])
                        raise osv.except_osv(_('Error'),
                            _("You cannot change the type of account from "
                              "'%s' to '%s' type because this associate "
                              "the same at least by concept '%s' and following"
                              " elements: \n '%s'") %
                            (_(old_type), _(new_type), _(name_model),
                             '[%s]' % (', '.join(res))))

        return True

    def _get_separator_format_account(self, cr, uid, format_id, context=None):
        '''
        Function _get_separator_format_account: Function that get back the
                                                separator format of account.
        @param format_id: Format
        @return: Returns separator.
                type: str
        '''
        format_obj = self.pool.get('df.format')
        separator = format_obj.browse(cr, uid, format_id.id,
                                      context=context).separator
        return separator

    def check_user_code_account(self, cr, uid, parent_id, user_code,
                                format_id, context=None):
        '''
        Function check_user_code_account: Function that checks the
                                          user_code field to validate 
                                          the required format in Cuba.
        @param user_code: account code entered by the user,
        @param parent_id: parent identifier,
        @param format_id: format identifier
        @return: Returns whether it meets the format.
                type: boolean
        '''

        level = self.browse(cr, uid, parent_id, context=context).level + 1
#        format_id = self._get_company_format(cr, uid, context=None)
        if format_id:
            format_obj = self.pool.get('df.format').\
                browse(cr, uid, format_id.id, context=context)
            ids = []
            check = False
            if format_obj.format_lines_id:
                ids.append(format_obj.format_lines_id.id)
                if format_obj.format_lines_id.child_parent_ids:
                    child = format_obj.format_lines_id.child_parent_ids[0]
                    ids.append(child.id)
                while child:
                    obj_fl = self.pool.get('df.format.line').\
                    browse(cr, uid, child.id, context=context)
                    if obj_fl.child_parent_ids:
                        child = obj_fl.child_parent_ids[0]
                        ids.append(child.id)
                    else:
                        child = None
                format_line_id = self.pool.get('df.format.line').\
                    search(cr, uid, [('level', '=', level), ('id', 'in', ids)])
                format_line = self.pool.get('df.format.line').\
                    browse(cr, uid, format_line_id, context=context)
                if format_line:
                    if len(user_code) <= format_line[0].length_level:
                        check = True
            return check
        else:
            return True

    def user_code_account(self, cr, uid, user_code, format_id, level,
                          context=None):
        '''
        Function user_code_account: Function code padded with zeros \
                                    account.
        @param user_code: account code entered by the user,
        @param level: level of account node,
        @param format_id: format identifier
        @return: Return the update of user_code .
                type: integer
        '''
        res = {}
        res['value'] = {}
        ids_format_line = self.pool.get('df.format').browse(cr, uid,
                            format_id, context=context).format_lines_id.id
        format_line_obj = self.pool.get('df.format.line').browse(cr, uid,
                            ids_format_line, context=context)
        format_line_level_id = self.pool.get('df.format.line').search(cr, uid,
                        [('parent_left', '>=', format_line_obj.parent_left),
                         ('parent_right', '<=', format_line_obj.parent_right),
                         ('level', '=', level)], context=context)
        length_level = self.pool.get('df.format.line').browse(cr, uid,
                            format_line_level_id[-1],
                            context=context).length_level

        listAux = list(user_code)
        ucodeL = len(user_code)
        if ucodeL < length_level:
            counter = length_level - ucodeL
            while counter > 0:
                listAux.insert(0, '0')
                counter = counter - 1
            return ''.join(listAux)
        elif ucodeL > length_level:
            values = user_code[:length_level]
            for cont in values:
                if cont != '0':
                    flag = False
                    break
                else:
                    flag = True
            if flag:
                return user_code[length_level:]
            else:
                user_code = None
                return user_code
        else:
            return user_code

    def _check_account_type(self, cr, uid, ids, context=None):
        return True

    _constraints = [
        (_check_account_type, 'Configuration Error! \nYou can not select an \
        account type with a deferral method different of "Unreconciled" \
        for accounts with internal type "Payable/Receivable"! ',
        ['user_type', 'type']),
    ]

    def onchange_type(self, cr, uid, ids, type_v, parent_id, context=None):
        '''
        Function onchange_type: Function that controls the internal type
                                change to create accounts.
        @param type_v: internal type entered by the user,
        @param parent_id: parent identifier
        @return: Returns a dict that contains definition for nature field.
                type: dict
        '''
        res = {}
        if  parent_id:
            nature = self.browse(cr, uid, parent_id, context=context).nature
            if nature == 'mixed':
                res['value'] = {'nature': [('mixed', _('Mixed'), True),
                                           ('creditor', _('Creditor')),
                                    ('debitor', _('Debitor'))
                                     ]}
            elif nature == 'creditor':
                res['value'] = {'nature': [('creditor', _('Creditor'), True)]}
            elif nature == 'debitor':
                res['value'] = {'nature': [('debitor', _('Debitor'), True)]}
            return res
        group1 = ['result']
        group2 = ['income', 'receivable']
        group3 = ['expense', 'payable', 'liquidity']
        if type_v in group1:
            res['value'] = {'nature': [('mixed', _('Mixed'), True)]}
#            return {
#                    'value': {
#                    'nature': [('mixed', 'mixed', True)]
#                    }}
        elif type_v in group2:
            res['value'] = {'nature': [('creditor', _('Creditor'), True)]}
#            return {
#                    'value': {
#                    'nature': [('creditor', 'creditor', True)]
#                    }}
        elif type_v in group3:
            res['value'] = {'nature': [('debitor', _('Debitor'), True)]}
#            return {
#                    'value': {
#                    'nature': [('debitor', 'debitor', True)]
#                    }}
        else:
            res['value'] = {'nature': [('mixed', _('Mixed'), True),
                                       ('creditor', _('Creditor')),
                                ('debitor', _('Debitor'))
                                 ]}
#            return {
#                    'value': {
#                    'nature': [('creditor', 'creditor'),
#                                ('debitor', 'debitor'),
#                                 ('mixed', 'mixed')]
#                    }}
        return res

    def onchange_parent_id(self, cr, uid, ids, user_code, parent_id,
                           context=None):
        '''
        Function onchange_parent_id: Function that controls the code
                                     change to create accounts.
        @param user_code: account code entered by the user,
        @param parent_id: parent identifier
        @return: Returns a dict that contains definition for code field.
                type: dict
        '''
        res = {}
        res['value'] = {}
        nature = [('creditor', _('Creditor')),
                    ('debitor', _('Debitor')),
                     ('mixed', _('Mixed'))]
        all_creditor = [('income', _('Income')),
                    ('receivable', _('Receivable')),
                    ('closed', _('Closed')),
                    ('view', _('View')),
                    ('other', _('Regular'), True),
                    ('consolidation', _('Consolidation'))]
        all_debitor = [('expense', _('Expense')),
                   ('payable', _('Payable')),
                   ('liquidity', _('Liquidity')),
                   ('view', _('View')),
                   ('other', _('Regular'), True),
                   ('consolidation', _('Consolidation'))]
        all_type = [('view', _('View')),
                   ('other', _('Regular'), True),
                    ('income', _('Income')),
                    ('expense', _('Expense')),
                    ('receivable', _('Receivable')),
                    ('payable', _('Payable')),
                    ('liquidity', _('Liquidity')),
                    ('consolidation', _('Consolidation')),
                    ('result', _('Result')),
                    ('closed', _('Closed'))]

        if parent_id:
            parent = self.browse(cr, uid, parent_id, context=context)
            res['value']['format_id'] = parent.format_id.id
            res['value']['level'] = parent.level
            nature = self.browse(cr, uid, parent_id, context=context).nature
            if nature == 'creditor':
                new_type = all_creditor
            if nature == 'debitor':
                new_type = all_debitor
            else:
                new_type = all_type

        if user_code and parent_id:
            parent_obj = self.browse(cr, uid, parent_id, context=context)
            if self.check_user_code_account(cr, uid, parent_id, user_code,
                    parent_obj.format_id if parent_obj.level != 0 else None,
                    context):
                if parent_obj.level == 0:
                    code = user_code
                else:
                    separator = self._get_separator_format_account(cr, uid,
                                                parent_obj.format_id, context)
                    code = parent_obj.code + str(separator) + user_code
                res['value']['code'] = code
                res['value']['nature'] = [(nature, nature)]
                res['value']['type'] = new_type
            else:
                warning = {
                    'title': _('Error'),
                    'message': _("The code format is invalid, "
                    "please try again.")
                }
                code = parent_obj.code
                res['value']['code'] = code
                res['value']['user_code'] = None
                res['value']['nature'] = [(nature, nature)]
                res['value']['type'] = new_type
                res['warning'] = warning
                return res
        elif parent_id:
            parent_obj = self.browse(cr, uid, parent_id, context=context)
            if parent_obj.level == 0:
                code = ''
            else:
                code = parent_obj.code
            res['value']['code'] = code
            res['value']['nature'] = [(nature, nature)]
            res['value']['type'] = new_type
        elif user_code:
            code = user_code
            res['value']['code'] = code
            res['value']['nature'] = nature
            res['value']['type'] = all_type
        else:
            res['value']['user_code'] = None
            res['value']['code'] = None
            res['value']['nature'] = nature
            res['value']['type'] = all_type
        return res

    def onchange_user_code(self, cr, uid, ids, user_code, parent_id, format_id,
                           context=None):
        '''
        Function onchange_user_code: Function that controls the code \
                                    change to create accounts.
        @param user_code: account code entered by the user,
        @param parent_id: parent identifier
        @return: Returns a dict that contains definition for code field.
                type:dict
        '''
        if context is None:
            context = {}
        res = {}
        res['value'] = {}
        if user_code and parent_id:
            parent_obj = self.browse(cr, uid, parent_id, context=context)
            if self.check_user_code_account(cr, uid, parent_id, user_code,
                    parent_obj.format_id if parent_obj.level != 0 else None,
                    context):
                if format_id:
                    level = parent_obj.level + 1
                    user_code = self.user_code_account(cr, uid, user_code,
                                                       format_id, level,
                                                       context)
                if not user_code:
                    warning = {
                        'title': _('Error'),
                        'message': _("The code format is invalid, "
                    "please try again.")
                        }
                    res['value']['user_code'] = None
                    res['value']['code'] = None
                    res['warning'] = warning
                    return res
                if parent_obj.level == 0:
                    code = user_code
                else:
                    separator = self._get_separator_format_account(cr, uid,
                                                parent_obj.format_id, context)
                    code = parent_obj.code + str(separator) + user_code
                res['value'] = {'code': code}
                res['value']['user_code'] = user_code
            else:
                warning = {
                    'title': _('Error'),
                    'message': _("The code format is invalid, "
                    "please try again.")
                }
                res['user_code'] = None
                res['warning'] = warning
                return res

        elif user_code:
            if re.match("[0-9]{1,6}$", user_code.encode('utf-8')) == None:
                warning = {
                    'title': _('Error'),
                    'message': _("The code format is invalid, "
                    "please try again.")
                }
                res['user_code'] = None
                res['warning'] = warning
                return res
            else:
                if format_id:
                    level = 1
                    user_code = self.user_code_account(cr, uid, user_code,
                                                       format_id, level,
                                                       context)
                if not user_code:
                    warning = {
                    'title': _('Error'),
                    'message': _("The code format is invalid, "
                    "please try again.")
                    }
                    res['user_code'] = user_code
                    res['code'] = user_code
                    res['warning'] = warning
                    return res
                res['value'] = {'code': user_code}
                res['value']['user_code'] = user_code
        return res

    def onchange_format(self, cr, uid, ids, user_code, parent_id, format_id,
                        context=None):
        '''
        Function onchange_type: Function that controls the format
                                change to create accounts.
        @param type_v: internal type entered by the user,
        @param parent_id: parent identifier
        @return: Returns a dict that contains definition for nature field.
                type: dict
        '''
        return self.onchange_user_code(cr, uid, ids, user_code, parent_id,
                                       format_id, context)

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: That function change the view type for
                                  code field.
        @param view_id: ids list views
        @param view_type: type of list view
        @param toolbar: contains a list of reports, wizards, and links related
                        to current model
        @return: Returns a dict that contains definition for fields, views,
        and toolbars.
                type: dict
       '''
        res = super(df_account_account, self).fields_view_get(cr, user,
                                                view_id, view_type,
                                                context, toolbar=toolbar,
                                                submenu=submenu)
        if view_type == 'form':
            res['fields']['code']['string'] = _('Code View')
        return res

    def write(self, cr, uid, ids, vals, context=None):
        '''
        Function write: Redeploying the function 'write' to save
                        the 'code' which is of type 'read only'
                        and update the childrens.
        @param vals: the current values for all fields to save
        @return: Returns the function 'write' with the new values​​.
                type: super
        '''

        if 'without_balance' in vals:
            move_line_obj = self.pool.get('account.move.line')
            move_line_ids = move_line_obj.search(cr, uid, [('account_id', 'in', ids)])
            if move_line_ids:
                raise osv.except_osv(_('Warning !'), _('You can not change the without balance at periods close field'
                                                                   ' due to the account it is linked to some account move lines!'))

        if 'parent_id' in vals or 'user_code' in vals:
            childrens_account_id = self.search(cr, uid, [('id', 'child_of',
                                    self.browse(cr, uid, ids[0], context).id),
                                    ('id', '!=', self.browse(cr, uid, ids[0],
                                                             context).id)])
            if childrens_account_id:
                format_id = self.browse(cr, uid, ids[0], context).format_id
                separator = self._get_separator_format_account(cr, uid,
                                                format_id, context)
                parent_code = vals.get('user_code', False)
                parent_parent_id = ids[0]
                for f in childrens_account_id:
                    res = {}
                    res['value'] = {}
                    cod = self._get_node_code_level_init(cr, uid, f, '',
                                        parent_parent_id, parent_code,
                                        separator, context)
                    res['code'] = cod
                    self.write(cr, uid, f, res, context=None)
        return super(df_account_account, self).write(cr, uid, ids, vals,
                                                     context=context)

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
            context=None, count=False):
        '''
        Function search: Redeploying the function 'search'
                         the account_account.
        @param vals: the current values for all fields to save
        @return: Returns the function 'search'.
                type: super
        '''
        if context is None:
            context = {}
        pos = 0

        while pos < len(args):

            if args[pos][0] == 'code' and args[pos][1] in ('like', 'ilike') \
            and args[pos][2]:
                args[pos] = ('code', '=like',
                             args[pos][2].replace('%', '') + '%')
            if args[pos][0] == 'journal_id':
                if not args[pos][2]:
                    del args[pos]
                    continue
                jour = self.pool.get('account.journal').browse(cr, uid,
                       args[pos][2], context=context)
                if (not (jour.account_control_ids or jour.type_control_ids)) \
                or not args[pos][2]:
                    args[pos] = ('type', 'not in', ('consolidation', 'view'))
                    continue
                ids3 = map(lambda x: x.id, jour.type_control_ids)
                ids1 = super(df_account_account, self).search(cr,
                       uid, [('user_type', 'in', ids3)])
                ids1 += map(lambda x: x.id, jour.account_control_ids)
                args[pos] = ('id', 'in', ids1)
            pos += 1

        if context and context.has_key('consolidate_children'):
            ids = super(df_account_account, self).search(cr, uid, args, offset,
                  limit, order, context=context, count=count)
            for consolidate_child in self.browse(cr, uid,
                context['account_id'], context=context).child_consol_ids:
                ids.append(consolidate_child.id)
            return ids

        return super(df_account_account, self).search(cr, uid, args, offset,
               limit, order, context=context, count=count)

df_account_account()
