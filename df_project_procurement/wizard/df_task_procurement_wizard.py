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
import time 
from datetime import datetime, date
from tools.translate import _
import netsvc

class df_task_procurement_wizard(osv.osv_memory):
    _name = "df.task.procurement.wizard"
    _description = "Task Procurement Wizard"
        
    _columns = {  
        'product_dummy_ids': fields.dummy(string='Task', 
                                            type='char'), 
        'location_id': fields.many2one('stock.location', 'Location', required = True),       
        'product_ids': fields.many2many('df.task.product', 
                                       'df_task_product_relation',
                                       'task_procurement_wizard_id', 'product_id','Products')
    }
    
    def default_get(self, cr, uid, fields, context=None):
        context = context or {} 
        res = super(df_task_procurement_wizard, self).default_get(cr, 
                                          uid, fields, context=context)
        task_id = context and context.get('task_id', False)
         
        task_product = self.pool.get('df.task.product')   
        task_product_ids = task_product.search(cr, uid, 
                                        [('task_id', '=', task_id),
                                         ('type', '=', 'product'),
                                         ('state', '=', 'new'),])
        res['product_dummy_ids'] = str(task_product_ids)       
        if context.has_key('product_id'):
            res['product_ids'] = [context['product_id']]
        else:          
            res['product_ids'] = task_product_ids
        return res
    
    def make_procure(self, cr, uid, ids, context=None):         
        task_product_pool = self.pool.get('df.task.product')        
        for product_wizard in self.browse(cr, uid, ids, context=context):            
            for product in product_wizard.product_ids:
                task_product_pool.generate_procurement( cr, uid, product, product_wizard.location_id.id)  
        return {'type': 'ir.actions.act_window_close'} 
    
  
df_task_procurement_wizard()
