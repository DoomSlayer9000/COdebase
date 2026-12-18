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

class df_account_report_central_journal(osv.osv_memory):
    """
    Class purpose:
        - Solution accounting class "account.central.journal" to filter 
          and configure the Desoft Account Central Journal Report options.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to add functionalities to Account Central Journal class (account.central.journal).

    Inherited model:
        - account.central.journal

    Model Fields:
        - account_ids: { type: (many2many), help: (List of accounts id) }
        - display_account: { type: (selection), help: (Account types to find its information, could be Accounts with movements or Specific accounts) }
    
    Related Views: "df_view_account_central_journal"

    """
    _name = 'account.central.journal'
    _description = 'Account Central Journal'
    _inherit = "account.central.journal"

    _columns = {
            'display_account': fields.selection([
                             ('movement', 'With movements'),
                             ('specific_accounts', 'Specifics')],
                             'Display Accounts', required=True),
            'account_ids': fields.many2many('account.account',
                            'df_account_report_central_journal_rel',
                            'central_journal_id', 'account_id', 'Journals',
                            required=True),
    }

    def _print_report(self, cr, uid, ids, data, context=None):
        '''
        Function _print_report: Returns a dictionary to print a PDF report.
        @param data: the form arguments from view like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a dictionary.
                type: dictionary
        ''' 
        data = self.pre_print_report(cr, uid, ids, data, context=context)
        data['form'].update(self.read(cr, uid, ids, ['sort_selection','display_account',
         'account_ids'], context=context)[0])
        if data['form']['display_account']== 'specific_accounts' :
            if not data['form']['account_ids']:
                raise osv.except_osv(_('Error'), _('You must select one or more accounts')) 
        return {
                'type': 'ir.actions.report.xml',
                'report_name': 'df_account_central_journal',
                'datas': data,
        }

df_account_report_central_journal()

#vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
