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


class df_account_operational_voucher_wizard(osv.osv_memory):
    """
    Class purpose:
        - Solution accounting class "df_account.operational.voucher" to filter 
          and configure the operational voucher options.

    Type of inheritances used:
        - Prototype Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of Account Central Journal class (account.common.journal.report).

    Inherited model:
        - account.common.journal.report

    Model Fields:
        - journal_ids: { type: (many2many), help: (List of journal to print its operational vouchers) }
    Related Views: "view_account_operational_voucher"

    """
    _name = 'df_account.operational.voucher'
    _description = 'Account Central Journal'
    _inherit = "account.common.journal.report"

    _columns = {
        'journal_ids': fields.many2many('account.journal',
                    'df_account_report_operational_voucher_journal_rel',
                    'account_id', 'journal_id', 'Journals', required=True),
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
        return {
                'type': 'ir.actions.report.xml',
                'report_name': 'df_account_operational_voucher_report',
                'datas': data,
        }

df_account_operational_voucher_wizard()
