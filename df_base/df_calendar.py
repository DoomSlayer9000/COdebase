# -*- coding: utf-8 -*-
from osv import fields, osv
from tools.translate import _

class res_alarm(osv.osv):
    _name = 'res.alarm'
    _inherit = 'res.alarm'
    _columns = {
        'name':fields.char('Name', size=256, required=True, translate=True),
}
res_alarm()

class resource_calendar_attendance(osv.osv):
    _inherit = "resource.calendar.attendance"
    _description = "Work Detail"      
        
    def check_hour_from1(self, cr, uid, ids, context=None):
        vals = self.read(cr, uid, ids[0], ['hour_from'])
        if vals['hour_from'] < 0.00 or vals['hour_from'] >= 24.00 :
            return False
        return True
            
    def check_hour_from2(self, cr, uid, ids, context=None):
        vals = self.read(cr, uid, ids[0], ['hour_from', 'hour_to'])
        if vals['hour_to'] < vals['hour_from']:
            return False
        return True
        
    def check_hour_to1(self, cr, uid, ids, context=None):
        vals = self.read(cr, uid, ids[0], ['hour_to'])
        if vals['hour_to'] > 24.00 or vals['hour_to'] < 0.00 :
            return False
        return True

    _constraints = [
        (check_hour_from1, _('Error! The start time must be greater than or equal to less than 00:00 and 24:00'), _(['hour_from'])),
        (check_hour_to1, _('Error! The end time must be greater than 00:00 and less than or equal to 24:00'), _(['hour_to'])),
        (check_hour_from2, _('Error! The start time should be less than or equal end time'), _(['hour_from', 'hour_to']))
    ]
            
resource_calendar_attendance()
