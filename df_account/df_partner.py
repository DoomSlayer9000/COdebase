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


class res_partner(osv.osv):
    """
    Class purpose:
        - Solution accounting class partner of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Partner of OpenERP.

    Inherited model:
        - res.partner

    Model Fields:
        - property_account_payable: { type: (property), help: (This account will be used instead of the default
                                                               one as the payable account for the current partner) }
        
        - property_account_receivable: { type: (property), help: (This account will be used instead of the default 
                                                                  one as the receivable account for the current partner) }
        
        - property_account_long_term_payable: { type: (property), help: (Account Long Term Payable) }
        
        - property_account_long_term_receivable: { type: (property), help: (Account Long Term Receivable) }
        
        - property_account_payable_effects: { type: (property), help: (Account Payable Effects) }
        
        - property_account_receivable_effects: { type: (property), help: (Account Receivable Effects) }
        
        - property_account_long_term_payable_effects: { type: (property), help: (Account Long Term Payable Effects) }
        
        - property_account_long_term_receivable_effects: { type: (property), help: (Account Long Term Receivable Effects) }
        
        - property_account_anticipate_payable: { type: (property), help: (Account Anticipate Payable) }
        
        - property_account_anticipate_receivable: { type: (property), help: (Account Anticipate Receivable) }
        
        - property_account_third_party_payable: { type: (property), help: (Account Third Party Payable) }
        
        - property_account_third_party_receivable: { type: (property), help: (Account Third Party Receivable) }
        
        - credit_limit: { type: (float), help: (Credit Limit) }
        
        - credit: { type: (function), help: (Total amount this customer owes you) }
        
        - debit: { type: (function), help: (Total amount you have to pay to this supplier) }
        
        - is_company: { type: (function), help: (This partner is a company) }

    Restrictions:
        - _check_credit_limit: (This function check to validate the credit limit is less than 1000000000)

    Related Views:
        - df_account_view_partner_property_form_inherit: {type : (form), inherit_id : (account.view_partner_property_form), redefinition_type: (attributes, after) }
        
        - df_account_view_res_partner_reconcile_inherit: {type : (tree), inherit_id : (account.view_res_partner_reconcile), redefinition_type: (attributes) }
        
        - df_view_partner_property_form_inherit: {type : (form), inherit_id : (account.view_partner_property_form), redefinition_type: (replace) }

    """
    _name = "res.partner"
    _inherit = "res.partner"
    _description = 'Partner'

    def _credit_debit_get(self, cr, uid, ids, field_names, arg, context=None):
        '''
        Function _credit_debit_get: This Function to show that obtains the credit and the debit for this partner.
        @param field_names: Fields Names
        @return: Returns a disc with the credit and the debit for this partner.
                  type: disc
        '''
        query = self.pool.get('account.move.line').\
        _query_get(cr, uid, context=context)
        ids_aux = []

        res_partner = self.browse(cr, uid, ids, context=context)[0]

        if res_partner.property_account_anticipate_payable:

            id_property_account_anticipate_payable = res_partner.\
            property_account_anticipate_payable.id
            ids_aux.append(id_property_account_anticipate_payable)

        elif  res_partner.property_account_anticipate_receivable:

            id_property_account_anticipate_receivable = res_partner.\
            property_account_anticipate_receivable.id
            ids_aux.append(id_property_account_anticipate_receivable)

        if ids_aux:
            cr.execute("""SELECT l.partner_id, a.type, SUM(l.debit-l.credit)
                          FROM account_move_line l
                          LEFT JOIN account_account a ON (l.account_id=a.id)
                          WHERE a.type IN ('receivable','payable')
                          AND a.id NOT IN %s
                          AND l.partner_id IN %s
                          AND (l.reconcile_id IS NULL or l.reconcile_partial_id IS NOT NULL)
                          AND """ + query + """
                          AND l.currency_id IS NULL
                          GROUP BY l.partner_id, a.type
                          """,
                       (tuple(ids_aux), tuple(ids),))
        else:
            cr.execute("""SELECT l.partner_id, a.type, SUM(l.debit-l.credit)
                          FROM account_move_line l
                          LEFT JOIN account_account a ON (l.account_id=a.id)
                          WHERE a.type IN ('receivable','payable')
                          AND l.partner_id IN %s
                          AND (l.reconcile_id IS NULL or l.reconcile_partial_id IS NOT NULL)
                          AND """ + query + """
                          AND l.currency_id IS NULL
                          GROUP BY l.partner_id, a.type
                          """,
                       (tuple(ids),))

        maps = {'receivable': 'credit', 'payable': 'debit'}
        res = {}
        for id in ids:
            res[id] = {}.fromkeys(field_names, 0)
        for pid, type, val in cr.fetchall():
            if val is None:
                val = 0
            res[pid][maps[type]] = (type == 'receivable') and val or -val

        if ids_aux:
            cr.execute("""SELECT l.partner_id, a.type, SUM(l.debit-l.credit)
                          FROM account_move_line l
                          LEFT JOIN account_account a ON (l.account_id=a.id)
                          WHERE a.type IN ('receivable','payable')
                          AND a.id IN %s
                          AND l.partner_id IN %s
                          AND (l.reconcile_id IS NULL or l.reconcile_partial_id IS NOT NULL)
                          AND """ + query + """
                          AND l.currency_id IS NULL GROUP BY l.partner_id, a.type
                          """,
                       (tuple(ids_aux), tuple(ids),))
        else:
            cr.execute("""SELECT l.partner_id, a.type, SUM(l.debit-l.credit)
                          FROM account_move_line l
                          LEFT JOIN account_account a ON (l.account_id=a.id)
                          WHERE a.type IN ('receivable','payable')
                          AND l.partner_id IN %s
                          AND (l.reconcile_id IS NULL or l.reconcile_partial_id IS NOT NULL)
                          AND """ + query + """
                          AND l.currency_id IS NULL GROUP BY l.partner_id, a.type
                          """,
                       (tuple(ids),))

        for pid, type, val in cr.fetchall():
            if val is None:
                val = 0
            if type == 'receivable':
                if res[pid][maps['payable']]:
                    val = res[pid][maps['payable']] + val
                res[pid][maps['payable']] = val
            else:
                if res[pid][maps['receivable']]:
                    val = res[pid][maps['receivable']] + val
                res[pid][maps['receivable']] = val

        return res

    def _credit_search(self, cr, uid, obj, name, args, context=None):
        '''
        Function _credit_search: This Function to show that he search for the partner credit.
        @param name: Partner Names
        @return: Returns a disc with the credit this partner.
                 type: disc
        '''
        return self._asset_difference_search(cr, uid, obj, name,
                                      'receivable', args, context=context)

    def _debit_search(self, cr, uid, obj, name, args, context=None):
        '''
        Function _credit_search: This Function to show the look for the partner debit.
        @param name: Partner Names
        @return: Returns a disc with the debit this partner.
                 type: disc
        '''
        return self._asset_difference_search(cr, uid, obj, name,
                                             'payable', args, context=context)

    def _is_company(self, cr, uid, ids, field_name, args,
                             context=None):
        '''
        Function _is_company: This show looks for the partners that are companies.
        @param field_name: Fields Names
        @return: Returns a disc with the information of than if partners are companies.
                 type: disc
        '''
        if context is None:
            context = {}
        result = {}
        for partner in self.browse(cr, uid, ids, context=context):
            result[partner.id] = (partner.company_id and 
                      partner.company_id.partner_id.id == partner.id or False)
        return result

    _columns = {
        'property_account_payable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Payable",
            view_load=True,
            domain="[('type', '=', 'payable')]",
            help="This account will be used instead of the default one as the payable account for the current partner",),
        'property_account_receivable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Receivable",
            view_load=True,
            domain="[('type', '=', 'receivable')]",
            help="This account will be used instead of the default one as the receivable account for the current partner"),
        'property_account_long_term_payable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Long Term Payable",
            view_load=True,
            domain="[('type', '=', 'payable')]"),
        'property_account_long_term_receivable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Long Term Receivable",
            view_load=True,
            domain="[('type', '=', 'receivable')]"),
        'property_account_payable_effects': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Payable Effects",
            view_load=True,
            domain="[('type', '=', 'payable')]"),
        'property_account_receivable_effects': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Receivable Effects",
            view_load=True,
            domain="[('type', '=', 'receivable')]"),
        'property_account_long_term_payable_effects': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Long Term Payable Effects",
            view_load=True,
            domain="[('type', '=', 'payable')]"),
        'property_account_long_term_receivable_effects': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Long Term Receivable Effects",
            view_load=True,
            domain="[('type', '=', 'receivable')]"),
        'property_account_anticipate_payable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Anticipate Payable",
            view_load=True,
            domain="[('type', '=', 'receivable')]"),
        'property_account_anticipate_receivable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Anticipate Receivable",
            view_load=True,
            domain="[('type', '=', 'payable')]"),
        'property_account_third_party_payable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Third Party Payable",
            view_load=True,
            domain="[('type', '=', 'payable')]"),
        'property_account_third_party_receivable': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Account Third Party Receivable",
            view_load=True,
            domain="[('type', '=', 'receivable')]"),
        'credit_limit':
                fields.float(string='Credit Limit'),
        'credit':
                fields.function(_credit_debit_get,
                                fnct_search=_credit_search,
                                string='Total Receivable', multi='dc',
                                help="Total amount this customer owes you."),
        'debit':
                fields.function(_credit_debit_get, fnct_search=_debit_search,
                                 string='Total Payable', multi='dc',
                    help="Total amount you have to pay to this supplier."),
        'is_company': fields.function(_is_company, invisible=True, method=True, type='boolean',
                             string='This partner is a company', store=True),
    }

    def _check_credit_limit(self, cr, uid, ids, context=None):
        '''
        Function _check_credit_limit: This function check to validate
                                      the credit limit is less than 1000000000
        
        @param ids: the partner to create or modify,
        @return: True or False if you can to save​​.
                 type: boolean
        '''
        obj_partner = self.browse(cr, uid, ids[0], context=context)
        if obj_partner.credit_limit > 1000000000:
            return False
        return True

    _constraints = [
        (_check_credit_limit,
         'Error ! The credit limit is invalid. The top is 1000000000.',
         ['credit_limit'])]

res_partner()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
