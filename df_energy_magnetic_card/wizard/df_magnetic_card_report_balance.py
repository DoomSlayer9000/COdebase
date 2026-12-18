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


class df_magnetic_card_report_balance(osv.osv_memory):
    """
    
    """
    _name = "df.magnetic.card.report.balance"
    _description = ""
    
    _columns = {
        #'month': fields.selection([('Ene','Enero'),('Feb','Febrero'),('Mar','Marzo'),('Abr','Abril'),('May','Mayo'),('Jun','Junio'),('Jul','Julio'),('Ago','Agosto'),('Sep','Septiembre'),('Oct','Octubre'),('Nov','Noviembre'),('Dic','Diciembre')], 'Month', required=True),
        'date_start': fields.date('Date start',required=True),
        'date_end': fields.date('Date end',required=True),        
        
    }
    _defaults = {
        #'month': lambda *a: time.strftime('%Y-%m'),
        'date_start': lambda *a: time.strftime('%Y-%m-01'),
        'date_end': lambda *a: time.strftime('%Y-%m-30'),        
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
        res = self.read(cr, uid, ids, ['date_start', 'date_end'], context=context)
        res = res and res[0] or {}
        datas['form'] = res
        if res.get('id',False):
            datas['ids']=[res['id']]
        
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'energy.magnetic.card.balance',
            'datas': datas,
        }

df_magnetic_card_report_balance()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: