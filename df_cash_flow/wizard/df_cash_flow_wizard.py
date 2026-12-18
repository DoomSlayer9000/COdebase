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
from osv import fields, osv
from tools.translate import _

PERIOD = [
              ('journal', _('Journal')),
              ('weekly', _('Weekly')),
              ('monthly', _('Monthly')),
              ('yearly', _('Yearly')),
]


class df_cash_flow_wizard(osv.osv_memory):

    _name = 'df.cash.flow.wizard'
    _description = 'Cash Flow'

    _defaults = {

    }

    _columns = {
        'period':
                fields.selection(PERIOD, 'Period',
                                     required=True,
                                     help="Period."),
        'currency_id':
            fields.many2one('res.currency', 'Currency', required=True,
                            help="Currency"),
        'start_date_journal':
                    fields.date('Start Date',
                                help="Start date of journal period"),
    }

    def print_report(self, cr, uid, ids, context=None):
        """
        To get the date and print the report
        @return : return report
        """
        if context is None:
            context = {}
        data = {'ids': ids}
        res = self.read(cr, uid, ids, ['period', 'currency_id',
                                            'start_date_journal'],
                                                        context=context)
        res = res and res[0] or {}
        data['form'] = res
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df_cash_flow',
            'datas': data,
       }


df_cash_flow_wizard()
