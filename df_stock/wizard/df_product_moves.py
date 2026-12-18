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


class product_moves(osv.osv_memory):
    _name = 'df_stock.product_moves'
    _description = 'Product Stock Moves'

    _columns = {
        'initial_date': fields.date('Initial Date'),
        'final_date': fields.date('Final Date'),
        
    }
    _defaults = {
        
    }

    def print_report(self, cr, uid, ids, context=None):
        """
        To get the date and print the report
        @return : return report
        """
        if context is None:
            context = {}
        datas = {'ids': context.get('active_ids', [])}
        res = self.read(cr, uid, ids, ['initial_date','final_date'], context=context)
        res = res and res[0] or {}
        
        datas['initial_date'] = res['initial_date']
        datas['final_date'] = res['final_date']
        
        
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'product.moves',
            'datas': datas,
       }
product_moves()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

