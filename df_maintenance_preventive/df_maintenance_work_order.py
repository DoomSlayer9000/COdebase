from osv import osv, fields

class df_maintenance_preventive_work_order(osv.osv):
    """
    Defines preventive work order that associated with intervention 
    """
    _name = 'df.maintenance.work.order'
    _inherit = 'df.maintenance.work.order' 
    _columns = {
        'intervention_id': fields.many2one('df.maintenance.intervention', 
                                           'Intervention', readonly=True)
    }

    def _get_orders_with_intervention(self, cr, uid, ids, context = None):
        return [ot for ot in self.browse(cr, uid, ids, context)
                if ot.intervention_id]

    def action_close(self, cr, uid, ids, context=None):
        """ Changes order state to close.
        @return: True
        """
        context = context or {}
        schedule_ids = []
        res = super(df_maintenance_preventive_work_order, self).\
              action_close(cr, uid, ids, context)
        schedule_obj = self.pool.get('df.maintenance.schedule')
        for ot in self._get_orders_with_intervention(cr, uid, ids, context):
            if ot.completion == 'finished':
                schedule_obj.reschedule(cr, uid, ot.object_id.id, 
                                        ot.intervention_id.id, 
                                        ot.date_end[:10])           
            schedule_ids.extend(schedule_obj.search(cr, uid, 
                            [('object_id', '=', ot.object_id.id),
                             ('intervention_id', '=', ot.intervention_id.id)],
                            context=context))
        if schedule_ids:
            schedule_obj.write(cr, uid, schedule_ids, {'order_id': False}, 
                               context)    
        return res
    
    def action_cancel(self, cr, uid, ids, context=None):
        """ Changes order state to cancel.
        @return: True
        """
        context= context or {};
        work_order_obj = super(df_maintenance_preventive_work_order, self)
        res = work_order_obj.action_cancel(cr, uid, ids, context)
        schedule_obj = self.pool.get('df.maintenance.schedule')
        schedule_ids = schedule_obj.search(cr, uid, [('order_id', 'in', ids)], 
                                          context=context)    
        schedule_obj.write(cr, uid, schedule_ids, {'order_id': False}, context)          
        return res

df_maintenance_preventive_work_order()




