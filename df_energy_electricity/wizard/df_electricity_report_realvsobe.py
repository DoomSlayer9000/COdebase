# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>).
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
import pooler
import time


class df_electricity_report_realvsobe(osv.osv_memory):
    """
    
    """
    _name = "df.electricity.report.realvsobe"
    _description = ""
    
    _columns = {
        'year_start': fields.integer('Year from',required=True ),
        'month_start': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month from', required=True),
        'year_end': fields.integer('Year until',required=True ),
        'month_end': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month until', required=True),
    }
    _defaults = {
        'year_start':  int(time.strftime('%Y', time.localtime())),
        'month_start': int(time.strftime('%m', time.localtime())),
        'year_end':  int(time.strftime('%Y', time.localtime())),
        'month_end': int(time.strftime('%m', time.localtime())),
    }

    def print_report(self, cr, uid, ids, context=None):
        """
         To get the date and print the report
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return : return report
        """
        if context is None:
            context = {}
        datas = {'ids': context.get('active_ids', [])}
        
        
        
        res = self.read(cr, uid, ids, ['year_start','month_start', 'year_end','month_end'], context=context)
        res = res and res[0] or {}
        
#        res = res and res[0] or {}
        datas['form'] = res
        if res.get('id',False):
            datas['ids']=[res['id']]
        
        
       
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df.electricity.realvsobe',
            'datas': datas,
            }
        
       
df_electricity_report_realvsobe()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: