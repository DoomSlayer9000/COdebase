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
import time



class df_energy_planning_fuel_plan(osv.osv):

    _name = "df.energy.planning.fuel.plan"
    _description = ""
    
    _columns = {        
        'year': fields.integer('Year', required=True),
        'visibility':fields.boolean('', required=False)
    }
    
    def onchange_year(self, cr, uid, ids, year, context=None):
        if len(str(year)) != 4 or year < 2000 :
            return {'value': {'visibility' : False }, 'warning': {
                       'title': _('Error !'),
                       'message' : _('The year must be 4 digits and greater than 1999.')
                    }} 
#            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        return {'value': {'visibility' : True  }}  
    
    _defaults = {
        'year':  int(time.strftime('%Y', time.localtime())),
        'visibility': False,           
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
        res = self.read(cr, uid, ids, ['year'], context=context)
        res = res and res[0] or {}
        datas['form'] = res
        if res.get('id',False):
            datas['ids']=[res['id']]
        
              
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df.planning.report.fuel.plan',
            'datas': datas,
        }
      
df_energy_planning_fuel_plan()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
