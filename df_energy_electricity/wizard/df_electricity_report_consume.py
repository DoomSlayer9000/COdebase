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


class df_electricity_report_consume(osv.osv_memory):
    """
    
    """
    _name = "df.electricity.report.consume"
    _description = ""
    
    _columns = {
        'year': fields.integer('Year',required=True ),
        'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
        'desc1': fields.char('Desc1', size=100),
        'desc2': fields.char('Des2', size=100),
        'desc3': fields.char('Desc3', size=100),
        'desc4': fields.char('Desc4', size=100),
    }
    _defaults = {
        'year':  int(time.strftime('%Y', time.localtime())),
        'month': int(time.strftime('%m', time.localtime())),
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
        
        
        
        res = self.read(cr, uid, ids, ['year','month', 'desc1','desc2','desc3','desc4'], context=context)
        res = res and res[0] or {}
#        res['year'] = int(res['date_start'][0:4])
#        res['month'] = int(res['date_start'][5:7])

        type_id = self.pool.get('df.energy.electricity.reading.schedule')
        hyid = type_id.search(cr, uid,[('id', '>=', '0')], order='number')
        type = self.pool.get('df.energy.electricity.reading.schedule').browse(cr,uid, hyid)
        res['desc1'] = '' 
        res['desc2'] = '' 
        res['desc3'] = '' 
        res['desc4'] = '' 
        i=1
        for d in type:
            
           if i==1:
              res['desc1']= d.description
           elif   i==2:
              res['desc2']= d.description
           elif   i==3:
              res['desc3']= d.description
           else: res['desc4']= d.description            
        
           i=i+ 1
        
#        res = res and res[0] or {}
        datas['form'] = res
        if res.get('id',False):
            datas['ids']=[res['id']]
        
        
       
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df.electricity.consume',
            'datas': datas,
            }
        
       
df_electricity_report_consume()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: