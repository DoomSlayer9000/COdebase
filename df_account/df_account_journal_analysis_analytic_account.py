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
import openerp


class df_account_journal_analysis_analytic_account(openerp.osv.osv.osv):
    """
    Class purpose:
        - Desoft solution to use for Account Journal Analysis of the Analytic Account.

    Type of inheritances used: none

    Inherited model: none

    Model Fields:
        - analytic_account_id: { type: (many2one), help: (Analytic Account use in the Analysis of the Analytic Account) }

        - nature: { type: (selection), help: (Account Nature use in the Analysis of the Analytic Account) }

        - nature: { type: (selection), help: (Account Nature use in the Analysis of the Analytic Account) }

        - journal_id: { type: (many2one), help: (Relation Inverse of the Journal) }

        - f_analytic_account: { type: (text), help: (Account Analytic Selected) }

    Related Views: none

    """
    _name = 'account.journal.analysis.analytic.account'
    
    def _get_f_analytic_account(self, cr, uid, context=None):
        '''
        Function _get_f_analytic_account: This function to get the analytic account. 

        @return: Returns a list that contains the analytic account.
                 type: list
        '''
        if context is None:
            context = {}
        temp = context.get('list_analytic_account', [])
        
        if temp:
            if type(temp) is list:
                return str(temp)
            else:
                return temp
        else:
            return "[]"

    _columns = {
        'analytic_account_id': fields.many2one('account.analytic.account',
                                'Analytic Account',
                                domain="[('type', '!=', 'view'), "
                                        "('id', 'not in', eval(f_analytic_account))]",
                                required=True),
        'nature': fields.selection([
                                    ('creditor', 'Creditor'),
                                    ('debitor', 'Debitor'),
                                    ('mixed', 'Mixed'), ], 'Nature Type', required=True,
                                    help="This attribute is reflected as such natures can have analytic accounts.\n"
                                         "'Creditor': Represents the credit obtained by the entity sales of their\n"
                                         "products or services.\n"
                                         "'Debitor': Represents the debit incurred by the entity in the course\n"
                                         "of its business.\n"
                                         "'Mixed': In certain periods or operations may behave in different\n"
                                         "ways depending on their balance. "),
        'journal_id': fields.many2one('account.journal', 'Journal'),
        'f_analytic_account':fields.text(_("Field"), required=False,
                                      invisible=True),
    }

    _defaults = {
        'f_analytic_account': lambda self, cr, uid, c:
            self._get_f_analytic_account(cr, uid, context=c),
    }

df_account_journal_analysis_analytic_account()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
