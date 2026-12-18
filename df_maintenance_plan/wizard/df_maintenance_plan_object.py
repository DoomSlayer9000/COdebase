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

class df_maintenance_plan_objects(osv.osv_memory):
    _name = "df.maintenance.plan.objects"
    _description = "Object Template Association"
        
    _columns = {
        'selection_type': fields.selection([('all','All'), 
                                     ('select','Select'),
                                     ('exclude_selected','Exclude selected')],
                                      'Selection', required=True),
        'object_category_ids': fields.dummy(string='Categories', 
                                            type='char'),        
        'object_ids': fields.many2many('df.maintenance.object', 
                                       'maintenance_object_plan_rel',
                                       'plan_object_id', 'object_id','Objects')
    }
    
    _defaults = {        
        'selection_type' : lambda *a: 'all'        
    }
    
    def default_get(self, cr, uid, fields, context=None):
        context = context or {} 
        res = super(df_maintenance_plan_objects, self).default_get(cr, 
                                          uid, fields, context=context)
        plan_type_id = context and context.get('plan_type_id', False) 
        resource_category_obj = self.pool.get('df.resource.category')   
        object_category_ids = resource_category_obj.search(cr, uid, 
                                        [('plan_type_id', '=', plan_type_id)])
        res['object_category_ids'] = str(object_category_ids)       
        return res  
    
    def create_plan(self, cr, uid, ids, context=None):        
        context = context or {} 
        object_ids = []
        object_pool = self.pool.get('df.maintenance.object')
        plan_pool = self.pool.get('df.maintenance.plan')            
        for record in self.browse(cr, uid, ids, context = context): 
            object_category_ids = context and context.get('object_category_ids', False) 
            plan_id = context and context.get('active_id', False) 
            if record.selection_type == 'all':
                object_ids = object_pool.search(cr, uid, 
                                             [('category_tool_id.id','in', 
                                             object_category_ids),
                                             ('maintenance_template_id', 
                                             '!=', False)], context = context)
            else:
                object_ids = [object.id for object in record.object_ids]
                if record.selection_type == 'exclude_selected':
                    plan_pool.check_objects(cr, uid, plan_id, object_ids, context)
                    object_ids = object_pool.search(cr, uid, 
                                      [('category_tool_id.id','in', 
                                                  object_category_ids),
                                      ('maintenance_template_id', '!=', False),                
                               ('id','not in', object_ids)], context = context)            
            plan_pool.create_plan(cr, uid, plan_id, object_ids, context) 
        return {'type': 'ir.actions.act_window_close'}   
df_maintenance_plan_objects()



