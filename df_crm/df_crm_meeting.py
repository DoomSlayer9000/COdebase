from datetime import date, time, datetime, timedelta
from osv import osv, fields
import re
import crm

from tools.translate import _


class df_crm_meeting(osv.osv):
    _name = "crm.meeting"
    _inherit = "crm.meeting"
    _description = "crm meeting"
    
    
    
    
    def _dates_validate(self, cr, uid, ids):

        for meeting in self.browse(cr, uid ,ids):

            date_deadline = meeting.date_deadline
            date_start = meeting.date
            if (date_start and date_deadline) and (date_deadline < date_start):
                return False
        return True

    _constraints = [(_dates_validate,'The end date must be greater than the start date.',[])]

    def onchange_date_deadline(self, cr, uid, ids, date, date_deadline, context = None):
        """Checks that the date is less than the end date
        :param date_need_end: if date_need_end is false do nothing
        :param date_planned: if date_planned is false do nothing
        """
        
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        
        if date and date_deadline:
            if date_deadline < date:
                raise osv.except_osv(_('Warning'), _('The end date must be greater than the start date.')) 
        return super(df_crm_meeting, self).onchange_dates(cr, uid, ids, date,False,date_deadline, context=None)
       
    def onchange_date(self, cr, uid, ids, start_date, duration=False, end_date=False, allday=False, context=None):
        
#        if start_date:
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        start = datetime.strptime(start_date, "%Y-%m-%d %H:%M:%S")
        if start.year < 2000:
            raise osv.except_osv(_('Warning !'),_("The year must be greater than or equal to 2000."))
                    
        return super(df_crm_meeting, self).onchange_dates(cr, uid, ids, start_date, duration=False, end_date=False, allday=False, context=None)
     
     
df_crm_meeting

class base_calendar(osv.osv):
    _name = "calendar.event"
    _description = "Calendar Event"
    _inherit = "calendar.event"
    
    
    
    
    
    def _dates_validate(self, cr, uid, ids):

        for event in self.browse(cr, uid ,ids):

            date_deadline = event.date_deadline
            date = event.date
            if (date and date_deadline) and (date_deadline < date):
                return False
        return True

    _constraints = [(_dates_validate,'The end date must be greater than the start date.',[])]

    def onchange_date_deadline(self, cr, uid, ids, date, date_deadline, context = None):
        """Checks that the date is less than the end date
        :param date_need_end: if date_need_end is false do nothing
        :param date_planned: if date_planned is false do nothing
        """
        
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        
        if date and date_deadline:
            if date_deadline < date:
                raise osv.except_osv(_('Warning'), _('The end date must be greater than the start date.')) 
        return super(base_calendar, self).onchange_dates(cr, uid, ids, date,False,date_deadline, context=None)
       
    
base_calendar

