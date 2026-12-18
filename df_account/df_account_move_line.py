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


from osv import fields, osv, orm
from tools.translate import _
import decimal_precision as dp
from lxml import etree
from operator import itemgetter
import netsvc
import time


class df_account_move_line(osv.osv):
    """
    Class purpose:
        - Desoft solution to validate input accounting entries according to their\
          nature

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Move Line of OpenERP.

    Inherited model:
        - account.move.line

    Model Fields:
        - accounte_id: { type: (many2one), help: (Account) }

        - reconcile_partner_wiz: { type: (many2one), help: (Reconcile Process) }

        - income_outcome_selected_account: { type: (boolean), help: (Income/Outcome Account) }

        - outcome_selected_account: { type: (boolean), help: (Outcome Account) }

        - partner_id_required: { type: (boolean), help: (Partner Id Required) }

        - move_id: { type: (many2one), help: (The move of this entry line.) }

        - journal_id: { type: (related), help: (The Journal of this entry line.) }

        - period_id: { type: (related), help: (The Period of this entry line.) }

        - analytic_account_id: { type: (many2one), help: (Analytic Account) }

        - indicator_id: { type: (many2one), help: (Expense Element) }

        - original_currency: { type: (many2one), help: (Original Currency) }

        - amount_original_currency: { type: (float), help: (The amount expressed in the original currency if it is a
                                                            multi-currency entry.) }

        - amount_residual_original_currency: { type: (function), help: (The residual amount on a
                                                                        receivable or payable of a journal entry expressed
                                                                        in its currency (maybe different of the company
                                                                        currency).) }

    Restrictions:
        - _check_move_nature: (Function that constrain check operation account nature.)

        - _check_both_distinct_zero: (Function that constrain that the credit and debit fields can't be equal
                                      to zero. Just one of them.)

        - _check_require_analysis_journal_move_line: (This function check type account require analysis)

        - _check_require_analysis_journal_move_line_analytic_account: (This function check type analytic account require analysis)

        - _check_currency_account_tax: (This function check to validate the currency of the move line.)

    Related Views:
        - df_view_move_line_tree_inherit: {type : (tree), inherit_id : (account.view_move_line_tree), redefinition_type: (before) }
        
        - df_view_move_line_form_inherit: {type : (form), inherit_id : (account.view_move_line_form), redefinition_type: (attributes, replace, before) }


    """
    _name = "account.move.line"
    _inherit = "account.move.line"

    def onchange_account_id(self, cr, uid, ids, journal_id, account_id,
                            context=None):
        '''
        Function onchange_account_id: This function runs each time the account is changed prior. 
                                      The same save the domain in selected accounts.

        @pararm journal_id: Journal Select

        @pararm account_id: Account Select

        @return: Returns a dict that contains the values of the domain.
                 type: dict
        '''
        res = {}
        if account_id and journal_id:
            account = self.pool.get('account.account').browse(cr, uid,
                                                              account_id)
            journal = self.pool.get('account.journal').browse(cr, uid,
                                                              journal_id)
            #Valores por Defecto 
            res['partner_id_required'] = False
            res['income_outcome_selected_account'] = False
            res['outcome_selected_account'] = False
            if journal.require_analysis:
                analysis_list = journal.analysis
                if len(analysis_list) != 0:
                    for analysis_elements in analysis_list:
                        if account.type == analysis_elements.internal_type.code:
                            if analysis_elements.require_parent:
                                res['partner_id_required'] = True
                            if analysis_elements.require_analytic_account:
                                res['outcome_selected_account'] = True
                            if analysis_elements.require_indicator:
                                res['income_outcome_selected_account'] = True
            domain = None
            if account.nature == 'debitor':
                domain = [('type', '!=', 'view'), ('outcome', '=', True)]
            elif account.nature == 'creditor':
                domain = [('type', '!=', 'view'), ('income', '=', True)]
            return {'value': res, 'domain': {'indicator_id': domain}}
        if account_id:
            domain = None
            account = self.pool.get('account.account').browse(cr, uid,
                                                              account_id)
            if account.nature == 'debitor':
                domain = [('type', '!=', 'view'), ('outcome', '=', True)]
            elif account.nature == 'creditor':
                domain = [('type', '!=', 'view'), ('income', '=', True)]
            return {'domain': {'indicator_id': domain}}

    def _return_message_constrain_nature(self, cr, uid, ids, context=None):
        '''
        Function _return_message_constrain_nature: Function that return the message of constrain 
                                                   check operation account nature.
        
        @return: Returns a message that contains a list of account whit
                 problems.
                 type:str
        '''
        if not context:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        error_list = []
        message = _("Can not create the accounting entry!\n The operation to "
                    "carry out goes against the nature of the accounts."
                   "The accounts are: ")
        for node in ids:
            account_obj = self.browse(cr, uid, node, context=context).account_id
            var = ' / '.join([account_obj.code, account_obj.name])
            error_list.append(var)

        for nodem in error_list:
            message += nodem + ', '
        message += _("please check of operation.")
        return _(message)

    def _check_move_nature(self, cr, uid, ids, context=None):
        '''
        Function _check_move_nature: Function that constrain 
                                     check operation account nature.
        
        @return: True or False if you can to save​​.
                 type: boolean
        '''
        if not context:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        move_line_obj = self.browse(cr, uid, ids[0])
        if (move_line_obj.journal_id.require_analysis and \
           not move_line_obj.journal_id.post_analysis) or \
           not move_line_obj.journal_id.require_analysis:
            first_check = True
            second_check = True

            ids_acc = self.browse(cr, uid, ids, context=context)[0].account_id.id
            nature = self.pool.get('account.account').browse(cr, uid, ids_acc,
                                                             context=context).nature
            if nature == 'debitor':
                cr.execute('SELECT (sum(debit)) as tot_debit \
                            FROM account_move_line l \
                            WHERE l.account_id = %s', (ids_acc,))
                sum_debit = cr.fetchone()[0] or 0.0

                cr.execute('SELECT (sum(credit)) as tot_credit \
                            FROM account_move_line l \
                            WHERE l.account_id = %s', (ids_acc,))
                sum_credit = cr.fetchone()[0] or 0.0
                if sum_debit < sum_credit:
                    first_check = False
            else:
                if nature == 'creditor':
                    cr.execute('SELECT (sum(debit)) as tot_debit \
                                FROM account_move_line l \
                                WHERE l.account_id = %s', (ids_acc,))
                    sum_debit = cr.fetchone()[0] or 0.0

                    cr.execute('SELECT (sum(credit)) as tot_credit \
                                FROM account_move_line l \
                                WHERE l.account_id = %s', (ids_acc,))
                    sum_credit = cr.fetchone()[0] or 0.0
                    if sum_credit < sum_debit:
                        first_check = False

            second_check = self._check_1st_level_account_nature(cr, uid,
                                                    ids_acc, context=context)
            return first_check and second_check

        return True

    def _check_1st_level_account_nature(self, cr, uid, ids_acc, context=None):
        '''
        Function _check_1st_level_account_nature: Function that constrain 
                                                 check operation in the first level account nature.
        
        @return: True or False if you can to save​​.
                 type: boole
        '''

        check = True

        acc_obj = self.pool.get('account.account').browse(cr, uid, ids_acc,
                                                        context=context)
        while acc_obj:
            if acc_obj.level == 1:
                break
            else:
                acc_obj = acc_obj.parent_id

        result = self.__compute(cr, uid, acc_obj.id, context)

        nature = self.pool.get('account.account').browse(cr, uid, acc_obj.id,
                                                    context=context).nature
        if nature == 'debitor':
            sum_debit = result.get(acc_obj.id, {}).get('debit', 0.0)
            sum_credit = result.get(acc_obj.id, {}).get('credit', 0.0)
            if sum_debit < sum_credit:
                check = False
        else:
            if nature == 'creditor':
                sum_debit = result.get(acc_obj.id, {}).get('debit', 0.0)
                sum_credit = result.get(acc_obj.id, {}).get('credit', 0.0)
                if sum_credit < sum_debit:
                    check = False

        return check

    def _get_children_and_consol(self, cr, uid, ids, context=None):
        '''
        Function _get_children_and_consol: This function search for all the children and all consolidated
                                           children (recursively) of the given account ids
        
        @return: Returns account ids
                 type: dict
        '''
        acc_reference = self.pool.get('account.account')
        ids2 = acc_reference.search(cr, uid,
                                   [('parent_id', '=', ids)], context=context)
        ids3 = []
        for rec in acc_reference.browse(cr, uid, ids2, context=context):
            for child in rec.child_consol_ids:
                ids3.append(child.id)
        if ids3:
            ids3 = self._get_children_and_consol(cr, uid, ids3, context)
        return ids2 + ids3

    def __compute(self, cr, uid, acc_id, context=None):
        '''
        Function __compute: Compute the balance, debit and/or credit for the provided
        
        @param acc_id: Account id list
        
        @return: Returns dict of account ids
                 type: dict
        '''
        acc_reference = self.pool.get('account.account')
        mapping = {
            'debit': "COALESCE(SUM(l.debit), 0) as debit",
            'credit': "COALESCE(SUM(l.credit), 0) as credit",
        }
        children_and_consolidated = self._get_children_and_consol(cr, uid,
                                                   acc_id, context=context)
        accounts = {}
        res = {}
        res1 = {}
        field_names = ['credit', 'debit']
        null_result = dict((fn, 0.0) for fn in field_names)
        if children_and_consolidated:
            aml_query = self.pool.get('account.move.line')._query_get(cr, uid,
                                                           context=context)

            wheres = [""]
            if aml_query.strip():
                wheres.append(aml_query.strip())
            filters = " AND ".join(wheres)
            request = ("SELECT l.account_id as id, " +\
                       ', '.join(mapping.values()) +
                       " FROM account_move_line l" \
                       " WHERE l.account_id IN %s " \
                            + filters +
                       " GROUP BY l.account_id")
            params = (tuple(children_and_consolidated),)
            cr.execute(request, params)

            for res in cr.dictfetchall():
                accounts[res['id']] = res

            children_and_consolidated.reverse()
            brs = list(acc_reference.browse(cr, uid, children_and_consolidated,
                                                             context=context))
            sums = {}
            currency_obj = self.pool.get('res.currency')
            while brs:
                current = brs.pop(0)
                for fn in field_names:
                    sums.setdefault(current.id, {})[fn] = accounts.\
                                            get(current.id, {}).get(fn, 0.0)
            credit = 0.0
            debit = 0.0
            for k, v in sums.items():
                debit += v.get('debit', 0.0)
                credit += v.get('credit', 0.0)

            res1[acc_id] = {'credit': credit, 'debit': debit}
        else:
            res1[acc_id] = null_result
        return res1

    def _check_both_distinct_zero(self, cr, uid, ids, context=None):
        '''
        Function _check_both_distinct_zero:Function that constrain that the credit and debit fields can't be equal
                                           to zero. Just one of them.

        @return: True or False if you can to save​​.
                 type:boolean
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        line_obj = self.browse(cr, uid, ids[0], context)
        if line_obj.debit == line_obj.credit == 0.0:
            raise osv.except_osv(_('Warning !'),
                    _("Error! In the move line:") + " \'" + line_obj.name +
                   "\' " + _("must have both, 'credit' and 'debit' fields can't"
                             " be equal to zero. Just one of them."))
            return False
        return True

    def _check_require_analysis_journal_move_line(self,
                                               cr, uid, ids, context=None):
        '''
        Function _check_require_analysis_journal_move_line: This function check type account require analysis
        
        @return: True or False if you can to save​​.
                type: boolean
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        move_line_obj = self.browse(cr, uid, ids[0])
        #Analizo si el journal asociado require analisis
        if move_line_obj.journal_id.require_analysis:
            analysis_list = move_line_obj.journal_id.analysis
            if len(analysis_list)!= 0:
                for analysis_elements in analysis_list:
                    #Analiso por cada elementos el tipo de cuenta y los elementos requeridos para el
                    if move_line_obj.account_id.type == analysis_elements.internal_type.code:
                        #Primero pregunto si require Partner_id
                        if analysis_elements.require_parent and not move_line_obj.partner_id:
                            raise osv.except_osv(_('Error'),
                                                 _("The account move line:") + " \"" + move_line_obj.name + "\" "
                                                + _('the type account selected is the type: "%s", the field '
                                                    '"Partner" is required in the associate journal. '
                                                    'Please check it before approve!') % _(analysis_elements.internal_type.name))
                            return False
                        elif analysis_elements.require_analytic_account and not move_line_obj.analytic_account_id:
                            raise osv.except_osv(_('Error'),
                                                 _("The account move line:") + " \"" + move_line_obj.name + "\" "
                                                + _('the type account selected is the type: "%s", the field '
                                                    '"Analytic Account" is required in the associate journal. '
                                                    'Please check it before approve!') % _(analysis_elements.internal_type.name))
                            return False
                        elif analysis_elements.require_indicator and not move_line_obj.indicator_id:
                            raise osv.except_osv(_('Error'),
                                                 _("The account move line:") + " \"" + move_line_obj.name + "\" "
                                                + _('the type account selected is the type: "%s", the field '
                                                    '"Indicator" is required in the associate journal. '
                                                    'Please check it before approve!') % _(analysis_elements.internal_type.name))
                            return False
            else:
                return False
        return True

    def _check_require_analysis_journal_move_line_analytic_account(self,
                                        cr, uid, ids, context=None):
        '''
        Function _check_require_analysis_journal_move_line_analytic_account: This function check type analytic account require analysis
        
        @return: True or False if you can to save​​.
                 type: boolean
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        move_line_obj = self.browse(cr, uid, ids[0])
        #Analizo si el journal asociado require analisis
        if move_line_obj.journal_id.require_analysis and \
           not move_line_obj.journal_id.post_analysis:
            analysis_analytic_account_list = move_line_obj.journal_id.analysis_analytic_account
            if len(analysis_analytic_account_list)!= 0 and move_line_obj.analytic_account_id:
                for analysis_elements in analysis_analytic_account_list:
                    #Analiso por la cuenta analitica y los elementos requeridos para el
                    if move_line_obj.analytic_account_id.id == analysis_elements.analytic_account_id.id:
                        #Primero Busco los totales de los Debitos y Creditos donde se encuentra la Cuenta Analítica
                        sum_debit = self.get_sum_debit_account_periodo_analytic_account (cr,
                                                                                         move_line_obj.period_id.id,
                                                                                         move_line_obj.analytic_account_id.id)
                        sum_credit = self.get_sum_credit_account_periodo_analytic_account (cr,
                                                                                           move_line_obj.period_id.id,
                                                                                           move_line_obj.analytic_account_id.id)
                        #Luego lo Analizo de Acuerdo con la Naturales
                        if analysis_elements.nature == 'creditor':
                            if sum_credit < sum_debit:
                                raise osv.except_osv(_('Warning !'),
                                         _('Can not create the accounting entry!\n The operation to '
                                           'carry out goes against the nature of the analytic account: "%s", defined in the journal.\n'
                                           'Please check of operation.') % move_line_obj.analytic_account_id.name)
                                return False
                        elif analysis_elements.nature == 'debitor':
                            if sum_debit < sum_credit:
                                raise osv.except_osv(_('Warning !'),
                                        _('Can not create the accounting entry!\n The operation to '
                                          'carry out goes against the nature of the analytic account: "%s", defined in the journal.\n'
                                          'Please check of operation.') % move_line_obj.analytic_account_id.name)
                                return False
                        else:
                            return True
        return True

    def get_sum_debit_account_periodo_analytic_account(self, cr,
                                        periodo_id, analytic_account_id):
        '''
        Function get_sum_debit_account_periodo_analytic_account: This function check the sum of the debit of the account 
                                                                 in the period and with the analytic account.
        
        @param periodo_id: Period
        
        @param analytic_account_id: Analytic Account.
        
        @return: Return sum of the debit of the account in the period and with the analytic account
                 type: int
        '''
        cr.execute('SELECT (sum(debit)) as tot_debit \
                        FROM account_move_line  as l \
                        WHERE l.period_id = %s and \
                        l.analytic_account_id = %s', (periodo_id,
                                               analytic_account_id))
        return cr.fetchone()[0] or 0.0

    def get_sum_credit_account_periodo_analytic_account(self, cr,
                                                        periodo_id,
                                                        analytic_account_id):
        '''
        Function get_sum_credit_account_periodo_analytic_account: This function check the sum of the credit of the account 
                                                                  in the period and with the analytic account.
        
        @param periodo_id: Period
        
        @param analytic_account_id: Analytic Account.
        
        @return: Return sum of the credit of the account in the period and with the analytic account
                 type: int
        '''
        cr.execute('SELECT (sum(credit)) as tot_debit \
                        FROM account_move_line  as l \
                        WHERE l.period_id = %s and \
                        l.analytic_account_id = %s', (periodo_id,
                                               analytic_account_id))

        return cr.fetchone()[0] or 0.0


    def _check_currency_account_tax(self, cr, uid, ids, context=None):
        '''
        Function _check_currency_account_tax: This function check to validate the currency of the move line.
        @return: Returns True or False if you can to save​​.
                type: boolean
        '''
        for l in self.browse(cr, uid, ids, context=context):
            if l.account_tax_id.currency_id:
                if not l.currency_id or not l.currency_id.id == l.account_tax_id.currency_id.id:
                    return False
        return True


    _constraints = [
        (_check_move_nature, _return_message_constrain_nature,
        ['debit', 'credit']),
        (_check_both_distinct_zero,
         _("Error! Both, credit and debit fields can't be equal "
         "to zero. Just one of them."),
         ['debit', 'credit']),
        (_check_require_analysis_journal_move_line,
         _("In the account move lines, the type account selected "
           "require analysis. Please check it before approve!"), ['journal_id']),
        (_check_require_analysis_journal_move_line_analytic_account,
         _('Can not create the accounting entry!\n The operation to '
        'carry out goes against the nature of the analytic account. Please check it before approve!'), ['journal_id']),
        (_check_currency_account_tax, _("The selected tax forces to provide a "
                                       "currency. You should remove the currency on the tax or select "
                                       "a multi-currency view on the journal."), ['currency_id'])
        ]

    def _amount_residual_original_currency(self, cr, uid, ids, field_names,
                                                        args, context=None):
        '''
        Function _amount_residual_original_currency: This function returns the residual amount of original currency on a
                                                     receivable or payable account.move.line.
                                                     By default, it returns an amount in the currency of this journal
                                                     entry (maybe different of the company currency), but if you pass
                                                     'residual_in_company_currency' = True in the context then the
        @param field_names: Field name
        
        @return: Returned amount will be in company currency.
        '''
        res = {}
        if context is None:
            context = {}
        cur_obj = self.pool.get('res.currency')
        for move_line in self.browse(cr, uid, ids, context=context):
            res[move_line.id] = {
                'amount_residual': 0.0,
                'amount_residual_original_currency': 0.0,
            }

            if move_line.reconcile_id:
                continue
            if not move_line.account_id.type in ('payable', 'receivable'):
                continue

            if move_line.original_currency:
                move_line_total = move_line.amount_original_currency
                sign = move_line.amount_original_currency < 0 and -1 or 1
            else:
                move_line_total = move_line.debit - move_line.credit
                sign = (move_line.debit - move_line.credit) < 0 and -1 or 1
            line_total_in_company_currency = move_line.debit -\
                                                     move_line.credit
            context_unreconciled = context.copy()
            if move_line.reconcile_partial_id:
                for payment_line in move_line.reconcile_partial_id.\
                                                            line_partial_ids:
                    if payment_line.id == move_line.id:
                        continue
                    if payment_line.original_currency and move_line.\
                        original_currency and payment_line.\
                        original_currency.id == move_line.original_currency.id:
                            move_line_total += payment_line.\
                                                amount_original_currency
                    else:
                        if move_line.original_currency:
                            context_unreconciled.update({'date': payment_line.\
                                                                        date})
                            amount_in_foreign_currency = cur_obj.compute(cr,
                             uid, move_line.company_id.original_currency.id,
                             move_line.original_currency.id,
                             (payment_line.debit - payment_line.credit),
                             round=False, context=context_unreconciled)
                            move_line_total += amount_in_foreign_currency
                        else:
                            move_line_total += (payment_line.debit -\
                                                        payment_line.credit)
                    line_total_in_company_currency += (payment_line.debit -\
                                                        payment_line.credit)

            result = move_line_total
            res[move_line.id]['amount_residual_original_currency'] = sign *\
            (move_line.original_currency and self.pool.get('res.currency').\
             round(cr, uid, move_line.original_currency, result) or result)
            res[move_line.id]['amount_residual'] = sign *\
                                                line_total_in_company_currency
        return res

    def _get_move_lines(self, cr, uid, ids, context=None):
        '''
        Function _amount_residual_original_currency: This function returns the move line of the move

        @return: Returned move line.
        '''
        result = []
        for move in self.pool.get('account.move').browse(cr, uid, ids,
                                                         context=context):
            for line in move.line_id:
                result.append(line.id)
        return result

    _columns = {
        'account_id': fields.many2one('account.account', 'Account',
                                      required=True, ondelete="cascade",
                                      domain=[('type', '<>', 'view'),
                                              ('type', '<>', 'closed')],
                                      select=2),
        'reconcile_partner_wiz': fields.many2one('account.partner.reconcile.process', 'Reconcile Process'),
        'income_outcome_selected_account': fields.boolean('Income/Outcome Account'),
        'outcome_selected_account': fields.boolean('Outcome Account'),
        'partner_id_required': fields.boolean('Partner Id Required'),
        'move_id': fields.many2one('account.move', 'Move', ondelete="cascade",
                                   help="The move of this entry line.",
                                   select=2, required=True),
        'journal_id': fields.related('move_id', 'journal_id', string='Journal',
                                type='many2one', relation='account.journal',
                                required=False, select=True, readonly=True,
                                 store={
                                    'account.move': (_get_move_lines,
                                                     ['journal_id'], 20)
                                }),
        'period_id': fields.related('move_id', 'period_id', string='Period',
                                    type='many2one', relation='account.period',
                                    required=False, select=True, readonly=True,
                                store={
                                    'account.move': (_get_move_lines,
                                                     ['period_id'], 20)
                                }),
        'analytic_account_id': fields.many2one('account.analytic.account',
                                'Analytic Account',
                                domain=[('type', '!=', 'view')]),
        'indicator_id': fields.many2one('df.indicator', 'Expense Element',
                                        domain=[('type', '!=', 'view')]),
        'original_currency': fields.many2one('res.currency',
                                             'Original Currency'),
        'amount_original_currency': fields.float('Amount Original Currency',
             help="The amount expressed in the original currency if it is a'\
          'multi-currency entry.", digits_compute=dp.get_precision('Account')),
        'amount_residual_original_currency': fields.\
                     function(_amount_residual_original_currency,\
                     string='Residual Amount Original Currency',
                     multi="residual", help="The residual amount on a"\
                     "receivable or payable of a journal entry expressed"\
                     "in its currency (maybe different of the company"
                     "currency).")
   }

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
               context=None, count=False):
        '''
        This function search: Function that get redefines
        the behavior of the search method.
        @param args: args,
        @param offset: offset,
        @param limit: limit,
        @param order: order,
        @param context: context arguments, like lang, time zone,
        @param count: count,
        @return: Returns a dictionary that contains the total of stubs
        can be used.
        '''
        if context is None:
            context = {}
        if context and context.get('next_partner_only', False):
            if not context.get('partner_id', False):
                partner = self.get_next_partner_only(cr, uid, offset, limit,
                                                     context)
            else:
                partner = context.get('partner_id', False)
            if not partner:
                return []
            args.append(('partner_id', '=', partner[0]))
        return super(df_account_move_line, self).search(cr, uid, args, offset,
                                                limit, order, context, count)

    def get_next_partner_only(self, cr, uid, offset=0, limit=1, context=None):
        cr.execute(
             """
             SELECT p.id
             FROM res_partner p
             RIGHT JOIN (
                SELECT l.partner_id AS partner_id, SUM(l.debit) AS debit, SUM(l.credit) AS credit
                FROM account_move_line l
                LEFT JOIN account_account a ON (a.id = l.account_id)
                    LEFT JOIN res_partner p ON (l.partner_id = p.id)
                    WHERE a.reconcile IS TRUE
                    AND l.reconcile_id IS NULL
                    AND (p.last_reconciliation_date IS NULL OR l.date > p.last_reconciliation_date)
                    AND l.state <> 'draft'
                    GROUP BY l.partner_id order by l.partner_id
                ) AS s ON (p.id = s.partner_id)
                WHERE debit > 0 AND credit > 0
                ORDER BY p.last_reconciliation_date LIMIT %s OFFSET %s""", (limit, offset, )
            )
        return cr.dictfetchall()

    def create_analytic_lines(self, cr, uid, ids, context=None):
        acc_ana_line_obj = self.pool.get('account.analytic.line')
        for obj_line in self.browse(cr, uid, ids, context=context):
            if obj_line.analytic_account_id:
                if obj_line.analytic_account_id and not obj_line.journal_id.analytic_journal_id:
                    raise osv.except_osv(_('No Analytic Journal !'),
                                        _("You have to define an analytic "\
                                          "journal on the '%s' journal!") %
                                         (obj_line.journal_id.name, ))
                amt = (obj_line.credit or  0.0) - (obj_line.debit or 0.0)
                vals_lines = {
                    'name': obj_line.name,
                    'date': obj_line.date,
                    'account_id': obj_line.analytic_account_id.id,
                    'unit_amount': obj_line.quantity,
                    'product_id': obj_line.product_id and
                    obj_line.product_id.id or False,
                    'product_uom_id': obj_line.product_uom_id and
                    obj_line.product_uom_id.id or False,
                    'amount': amt,
                    'general_account_id': obj_line.account_id.id,
                    'journal_id': obj_line.journal_id.analytic_journal_id.id,
                    'ref': obj_line.ref,
                    'move_id': obj_line.id,
                    'user_id': uid,
                    'indicator_id': obj_line.indicator_id.id,
                }
                acc_ana_line_obj.create(cr, uid, vals_lines)
        return True

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating the 
                                  view for account.move.line model.
        @pararm view_id: Model View.
        @pararm view_type: Model Type View.
        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        journal_pool = self.pool.get('account.journal')
        if context is None:
            context = {}
        result = super(df_account_move_line, self).fields_view_get(cr, uid,
                        view_id, view_type, context=context, toolbar=toolbar,
                        submenu=submenu)
        if view_type != 'tree':
            #Remove the toolbar from the form view
            if view_type == 'form':
                if result.get('toolbar', False):
                    result['toolbar']['action'] = []
            #Restrict the list of journal view in search view
            if view_type == 'search' and result['fields'].get('journal_id', False):
                result['fields']['journal_id']['selection'] = journal_pool.name_search(cr, uid, '', [], context=context)
                ctx = context.copy()
                #we add the refunds journal in the selection field of journal
                if context.get('journal_type', False) == 'sale':
                    ctx.update({'journal_type': 'sale_refund'})
                    result['fields']['journal_id']['selection'] += journal_pool.name_search(cr, uid, '', [], context=ctx)
                elif context.get('journal_type', False) == 'purchase':
                    ctx.update({'journal_type': 'purchase_refund'})
                    result['fields']['journal_id']['selection'] += journal_pool.name_search(cr, uid, '', [], context=ctx)
            return result
        if context.get('view_mode', False):
            return result
        fld = []
        fields = {}
        flds = []
        title = _("Accounting Entries") #self.view_header_get(cr, uid, view_id, view_type, context)

        ids = journal_pool.search(cr, uid, [])
        journals = journal_pool.browse(cr, uid, ids, context=context)
        all_journal = [None]
        common_fields = {}
        total = len(journals)
        for journal in journals:
            all_journal.append(journal.id)
            for field in journal.view_id.columns_id:
                if not field.field in fields:
                    fields[field.field] = [journal.id]
                    fld.append((field.field, field.sequence))
                    flds.append(field.field)
                    common_fields[field.field] = 1
                else:
                    fields.get(field.field).append(journal.id)
                    common_fields[field.field] = common_fields[field.field] + 1
        fld.append(('period_id', 3))
        fld.append(('journal_id', 10))
        fld.append(('income_outcome_selected_account', 11))
        fld.append(('outcome_selected_account', 12))
        flds.append('period_id')
        flds.append('journal_id')
        flds.append('income_outcome_selected_account')
        flds.append('outcome_selected_account')
        fields['period_id'] = all_journal
        fields['journal_id'] = all_journal
        fld = sorted(fld, key=itemgetter(1))
        widths = {
            'statement_id': 50,
            'state': 60,
            'tax_code_id': 50,
            'move_id': 40,
        }

        document = etree.Element('tree', string=title, editable="top",
                                 refresh="5", on_write="on_create_write",
                            colors="red:state=='draft';black:state=='valid'")
        fields_get = self.fields_get(cr, uid, flds, context)
        for field, _seq in fld:
            if common_fields.get(field) == total:
                fields.get(field).append(None)
            # if field=='state':
            #     state = 'colors="red:state==\'draft\'"'
            f = etree.SubElement(document, 'field', name=field)

            if field == 'debit':
                f.set('sum', _("Total debit"))

            elif field == 'credit':
                f.set('sum', _("Total credit"))

            elif field == 'move_id':
                f.set('required', 'True')

            elif field == 'account_tax_id':
                f.set('domain', "[('parent_id', '=' ,False)]")
                f.set('context', "{'journal_id': journal_id}")

            elif field == 'account_id' and journal.id:
                f.set('domain', "[('journal_id', '=', journal_id),('type','!=','view'), ('type','!=','closed')]")
                f.set('on_change', 'onchange_account_id(journal_id, account_id)')

            elif field == 'partner_id':
                f.set('on_change', 'onchange_partner_id(move_id, partner_id, account_id, debit, credit, date, journal_id)')

            elif field == 'journal_id':
                f.set('context', "{'journal_id': journal_id}")

            elif field == 'statement_id':
                f.set('domain', "[('state', '!=', 'confirm'),('journal_id.type', '=', 'bank')]")
                f.set('invisible', 'True')

            elif field == 'date':
                f.set('on_change', 'onchange_date(date)')

            elif field == 'analytic_account_id':
                # Currently it is not working due to being executed by superclass's fields_view_get
                f.set('groups', 'analytic.group_analytic_accounting')
                f.set('attrs', "{'required':[('outcome_selected_account','!=',False)]}")

            if field in ('amount_currency', 'currency_id'):
                f.set('on_change', 'onchange_currency(account_id, amount_currency, currency_id, date, journal_id)')
                f.set('attrs', "{'readonly': [('state', '=', 'valid')]}")

            if field in widths:
                f.set('width', str(widths[field]))

            if field in ('journal_id',):
                f.set("invisible", "context.get('journal_id', False)")

            elif field in ('period_id',):
                f.set("invisible", "context.get('period_id', False)")

            elif field in ('income_outcome_selected_account',):
                f.set('invisible', 'True')

            elif field in ('outcome_selected_account',):
                f.set('invisible', 'True')

            elif field in ('indicator_id',):
                f.set('groups', 'analytic.group_analytic_accounting')
                f.set('attrs', "{'required':[('income_outcome_selected_account' ,'!=', False)]}")
                pass

            orm.setup_modifiers(f, fields_get[field], context=context,
                                in_tree_view=True)

        result['arch'] = etree.tostring(document, pretty_print=True)
        #atg
        if view_type in ['tree', 'form']:
            domain = "[('module','=',False), ('state','!=','posted')]"
            domain_a = "[('type', '!=', 'view')]"
            attrs = "{'required': [('account_id.type', '=', 'expense')]}"
            doc = etree.XML(result['arch'])
            node = doc.xpath("//field[@name='move_id']")[0]
            node.set('domain', domain)
            node.set('attrs', "{'required': True}")
            node = doc.xpath("//field[@name='analytic_account_id']")[0]
            node.set('domain', domain_a)
            node.set('groups', 'analytic.group_analytic_accounting')
            attrs_analytic_account_id = "{'required':[('outcome_selected_account','!=',False)]}"
            node.set('attrs', attrs_analytic_account_id)

            orm.setup_modifiers(node, fields_get['analytic_account_id'], context=context,
                                in_tree_view=True)

            node = doc.xpath("//field[@name='indicator_id']")[0]
            node.set('groups', 'analytic.group_analytic_accounting')
            attrs_indicator_id = "{'required': [('income_outcome_selected_account','!=',False)]}"
            node.set('attrs', attrs_indicator_id)

            orm.setup_modifiers(node, fields_get['indicator_id'], context=context,
                                in_tree_view=True)

            result['arch'] = etree.tostring(doc, pretty_print=True)
        result['fields'] = fields_get
        return result

    def _update_journal_check(self, cr, uid, journal_id, period_id,
                              context=None):
        journal_obj = self.pool.get('account.journal')
        period_obj = self.pool.get('account.period')
        jour_period_obj = self.pool.get('account.journal.period')
        cr.execute('SELECT state FROM account_journal_period WHERE journal_id = %s AND period_id = %s', (journal_id, period_id))
        result = cr.fetchall()
        for (state,) in result:
            if state == 'done':
                raise osv.except_osv(_('Error !'), _('You can not add/modify entries in a journal for a closed period.'))
        if not result:
            journal = journal_obj.browse(cr, uid, journal_id, context=context)
            period = period_obj.browse(cr, uid, period_id, context=context)
            jour_period_obj.create(cr, uid, {
                'name': (journal.code or journal.name) + ':' + (period.name or ''),
                'journal_id': journal.id,
                'period_id': period.id
            })
        return True

    def reconcile(self, cr, uid, ids, type='auto', writeoff_acc_id=False, writeoff_period_id=False, writeoff_journal_id=False, context=None):
        account_obj = self.pool.get('account.account')
        move_obj = self.pool.get('account.move')
        move_rec_obj = self.pool.get('account.move.reconcile')
        partner_obj = self.pool.get('res.partner')
        currency_obj = self.pool.get('res.currency')
        lines = self.browse(cr, uid, ids, context=context)
        unrec_lines = filter(lambda x: not x['reconcile_id'], lines)
        credit = debit = 0.0
        currency = 0.0
        account_id = False
        partner_id = False
        if context is None:
            context = {}
        company_list = []
        for line in self.browse(cr, uid, ids, context=context):
            if company_list and not line.company_id.id in company_list:
                raise osv.except_osv(_('Warning !'), _('To reconcile the entries company should be the same for all entries'))
            company_list.append(line.company_id.id)
        for line in unrec_lines:
            if line.state <> 'valid':
                raise osv.except_osv(_('Error'),
                        _('Entry "%s" is not valid !') % line.name)
            credit += line['credit']
            debit += line['debit']
            currency += line['amount_currency'] or 0.0
            account_id = line['account_id']['id']
            partner_id = (line['partner_id'] and line['partner_id']['id']) or False
        writeoff = debit - credit

        # Ifdate_p in context => take this date
        if context.has_key('date_p') and context['date_p']:
            date=context['date_p']
        else:
            date = time.strftime('%Y-%m-%d')

        cr.execute('SELECT account_id, reconcile_id '\
                   'FROM account_move_line '\
                   'WHERE id IN %s '\
                   'GROUP BY account_id,reconcile_id',
                   (tuple(ids), ))
        r = cr.fetchall()
        #TODO: move this check to a constraint in the account_move_reconcile object
        if not unrec_lines:
            raise osv.except_osv(_('Error'), _('Entry is already reconciled'))
        account = account_obj.browse(cr, uid, account_id, context=context)
        if r[0][1] != None:
            raise osv.except_osv(_('Error'), _('Some entries are already reconciled !'))

        if (not currency_obj.is_zero(cr, uid, account.company_id.currency_id, writeoff)) or \
           (account.currency_id and (not currency_obj.is_zero(cr, uid, account.currency_id, currency))):
            if not writeoff_acc_id:
                raise osv.except_osv(_('Warning'), _('You have to provide an account for the write off/exchange difference entry !'))
            if writeoff > 0:
                debit = writeoff
                credit = 0.0
                self_credit = writeoff
                self_debit = 0.0
            else:
                debit = 0.0
                credit = -writeoff
                self_credit = 0.0
                self_debit = -writeoff
            # If comment exist in context, take it
            if 'comment' in context and context['comment']:
                libelle = context['comment']
            else:
                libelle = _('Write-Off')

            cur_obj = self.pool.get('res.currency')
            cur_id = False
            amount_currency_writeoff = 0.0
            if context.get('company_currency_id',False) != context.get('currency_id',False):
                cur_id = context.get('currency_id',False)
                for line in unrec_lines:
                    if line.currency_id and line.currency_id.id == context.get('currency_id',False):
                        amount_currency_writeoff += line.amount_currency
                    else:
                        tmp_amount = cur_obj.compute(cr, uid, line.account_id.company_id.currency_id.id, context.get('currency_id',False), abs(line.debit-line.credit), context={'date': line.date})
                        amount_currency_writeoff += (line.debit > 0) and tmp_amount or -tmp_amount

            writeoff_lines = [
                (0, 0, {
                    'name': libelle,
                    'debit': self_debit,
                    'credit': self_credit,
                    'account_id': account_id,
                    'date': date,
                    'partner_id': partner_id,
                    'currency_id': cur_id or (account.currency_id.id or False),
                    'amount_currency': amount_currency_writeoff and -1 * amount_currency_writeoff or (account.currency_id.id and -1 * currency or 0.0)
                }),
                (0, 0, {
                    'name': libelle,
                    'debit': debit,
                    'credit': credit,
                    'account_id': writeoff_acc_id,
                    'analytic_account_id': context.get('analytic_id', False),
                    'date': date,
                    'partner_id': partner_id,
                    'currency_id': cur_id or (account.currency_id.id or False),
                    'amount_currency': amount_currency_writeoff and amount_currency_writeoff or (account.currency_id.id and currency or 0.0)
                })
            ]

            writeoff_move_id = move_obj.create(cr, uid, {
                'period_id': writeoff_period_id,
                'journal_id': writeoff_journal_id,
                'date':date,
                'state': 'draft',
                'line_id': writeoff_lines,
                'narration': libelle,
            })

            writeoff_line_ids = self.search(cr, uid, [('move_id', '=', writeoff_move_id), ('account_id', '=', account_id)])
            if account_id == writeoff_acc_id:
                writeoff_line_ids = [writeoff_line_ids[1]]
            ids += writeoff_line_ids

        r_id = move_rec_obj.create(cr, uid, {
            'type': type,
            'line_id': map(lambda x: (4, x, False), ids),
            'line_partial_ids': map(lambda x: (3, x, False), ids)
        })
        wf_service = netsvc.LocalService("workflow")
        # the id of the move.reconcile is written in the move.line (self) by the create method above
        # because of the way the line_id are defined: (4, x, False)
        for id in ids:
            wf_service.trg_trigger(uid, 'account.move.line', id, cr)

        if lines and lines[0]:
            partner_id = lines[0].partner_id and lines[0].partner_id.id or False
            if partner_id and context and context.get('stop_reconcile', False):
                partner_obj.write(cr, uid, [partner_id], {'last_reconciliation_date': time.strftime('%Y-%m-%d %H:%M:%S')})
        return r_id

    _defaults = {
        'income_outcome_selected_account': False,
        'outcome_selected_account': False,
        'partner_id_required': False
    }

"""
    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                            context=None, toolbar=False, submenu=False):
#        if context is None:
#            context = {}
#        context['view_mode'] = True
        res = super(df_account_move_line, self).fields_view_get(cr, uid,
        view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        if view_type in ['tree', 'form']:
            domain = "[('module','=',False), ('state','!=','posted')]"
            domain_a = "[('type', '!=', 'view')]"
            attrs = "{'required': [('account_id.type', '=', 'expense')]}"
            doc = etree.XML(res['arch'])
            node = doc.xpath("//field[@name='move_id']")[0]
            node.set('domain', domain)
            node = doc.xpath("//field[@name='analytic_account_id']")[0]
            node.set('domain', domain_a)
            node.set('groups', 'analytic.group_analytic_accounting')
            node.set('attrs', "{'required': True}")
            node = doc.xpath("//field[@name='move_id']")[0]
            node.set('attrs', "{'required': True}")
            res['arch'] = etree.tostring(doc)
        return res
"""
df_account_move_line()
