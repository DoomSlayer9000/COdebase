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

class df_maintenance_preventive_make_do_schedule(osv.osv_memory):
    _name = "df.maintenance.make.schedule"
    _description = "Give executed intervention by"
        
    _columns = {                                  
        'object_id': 
            fields.many2one('df.maintenance.object', 'Maintenance object', \
                            readonly=True), 
        'intervention_id': 
            fields.many2one('df.maintenance.intervention', 'Intervention', \
                            readonly=True),
        'executed_date': 
            fields.date('Executed date', required=True)        
    } 
    
    def default_get(self, cr, uid, fields, context=None):
        if context is None:
            context = {}
        res = super(df_maintenance_preventive_make_do_schedule, \
                    self).default_get(cr, uid, fields, context=context)
        schedule_id = context and context.get('active_id', False) 
        schedule_pool = self.pool.get('df.maintenance.schedule')  
        schedule =  schedule_pool.browse(cr, uid, schedule_id, 
                                                            context = context)
        res['object_id'] = schedule.object_id.id
        res['intervention_id'] = schedule.intervention_id.id 
        return res      
    
    def action_make_do(self, cr, uid, ids, context=None):        
        if context == None:
            context = {}  
        schedule_pool = self.pool.get('df.maintenance.schedule')           
        for make_schedule in self.browse(cr, uid, ids, context = context):  
            schedule_pool.reschedule(cr, uid, make_schedule.object_id.id, 
                                    make_schedule.intervention_id.id, \
                                    make_schedule.executed_date)                
        return {'type': 'ir.actions.act_window_close'}
    
    def _check_date(self, cr, uid, ids):
        for make_schedule in self.browse(cr, uid, ids):
            if make_schedule.executed_date > time.strftime('%Y-%m-%d'):
                return False
        return True
    
    def _msg_date(self, cr, uid, ids, context=None):
        raise osv.except_osv(_('Error occurred while validating the field(s)'), _('The execute date must be equal to or less than today.'))
    
    _constraints = [(_check_date, _msg_date, ['executed_date'])]    
    
df_maintenance_preventive_make_do_schedule()
