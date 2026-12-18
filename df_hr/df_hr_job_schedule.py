# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
from tools.translate import _
import re
import time
import datetime
from datetime import timedelta
import math

VALS = {}
class resource_calendar(osv.osv):
    """Employee's working schedules"""

    _inherit = "resource.calendar"

    def _function_get_worked_hours(self, cr, uid, ids, name=None, args=None, context=None):
        """ Returns the number of worked hours
        :return: dict of values containing id=>nmb of hours
        :rtype: dict
        """
        res = {}

        for work_schedule in self.browse(cr, uid, ids, context=context):
            sum = 0.0
            for shift in work_schedule.shift_ids:
                sum += shift.worked_time
            res[work_schedule.id] = sum
        return res

    def on_change_shifts(self, cr, uid, ids, shift_ids, context=None):
        """ Updates worked hours at view when user change shifts
        :return: dict of values
        """
        sum = 0.0
        shift_obj = self.pool.get('resource.calendar.attendance')
        horary_shift_obj = self.pool.get('df.hr.horary.shift')
        cont = 0
        for record in shift_ids:
            shift_id = None
            if record[0] == 4:
                shift_id = horary_shift_obj.read(cr,uid,record[1],['shift_id'])['shift_id'][0]
            if record[0] == 0 or record[0] == 1:
                if 'shift_id' in record[2]:
                    shift_id = record[2]['shift_id']
                else:
                    shift_id = horary_shift_obj.read(cr,uid,record[1],['shift_id'])['shift_id'][0]
            if shift_id:
                cont += 1
                sum += shift_obj.read(cr,uid,shift_id,['worked_time'])['worked_time']
        if ids:
            VALS[ids[0]] =  cont
        else:
            VALS['id'] = len(shift_ids)
        return {'value':{'worked_hours':sum}}

    def create(self, cr, uid, vals, context=None):
        """ Override original method to blank VALS dictionary """
        VALS = {}
        return super(resource_calendar, self).create(cr, uid,vals,context=context)

    def write(self, cr, uid,ids, vals, context=None):
        """ Override original method to blank VALS dictionary """
        VALS = {}
        return super(resource_calendar, self).write(cr, uid,ids,vals,context=context)

    def unlink(self, cr, uid, ids, context=None):
        """ Override original method to blank VALS dictionary and do some validations
        :raise ValidateError: if user try to remove a schedule used by contracts
        """
        VALS = {}
        for obj in self.browse(cr,uid,ids):
            if self.pool.get('hr.contract').search(cr,uid,[('working_hours','=',obj.id)],context=context):
                raise osv.except_osv('Error',_('The schedule is used by contracts and can not be deleted.'))
            list_ids = self.pool.get('df.hr.horary.shift').search(cr,uid,[('calendar_id','=',obj.id)])
            if list_ids:
                self.pool.get('df.hr.horary.shift').unlink(cr,uid,list_ids,context)
        return super(resource_calendar, self).unlink(cr, uid,ids,context=context)

    _columns = {
        'date_start' : fields.date('Date Start',help="The start date must be less or equal than today"),
        'type':fields.selection((('f', 'Free'), ('m', 'Marking')), 'Type', required=True),
        'worked_hours': fields.function(_function_get_worked_hours, string='Work time',method = True),
        'shift_ids': fields.one2many('df.hr.horary.shift','calendar_id','Shifts'),
    }

    def _get_default_date_start(self, cr, uid, context=None):
        """ Returns default start date """
        start_date = self.pool.get('res.company').read(cr, uid, self.pool.get('res.users').get_current_company(cr, uid)[0][0], ['start_date'])['start_date']
        date = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
        #If it is not Monday, the seek the first Monday after start_date
        if date.weekday() != 0:
            while date.weekday() != 0:
                date = date + timedelta(days=1)
            if date <= datetime.date.today():
                return str(date)
        return start_date

    _defaults = {
                'date_start':_get_default_date_start,
                'type':'f',
    }

    def _check_overlapped(self, cr, uid, ids, context=None):
        ''' Check whether the shifts of the working schedules are overlapped  '''
        if len(ids) == 1:
            return True
        cr.execute('select c.shift_id,c.order from df_hr_horary_shift c inner join resource_calendar_attendance r \
        on c.shift_id = r.id where c.calendar_id = %s and (r.hour_to - r.hour_from - r.time_out) <> 0 \
        order by c.order', (str(ids[0]),))
        records = cr.fetchall()
        shift_days = [record[1] for record in records]
        for index in range(1, len(ids)):
            cr.execute('select c.shift_id,c.order from df_hr_horary_shift c inner join resource_calendar_attendance r \
            on c.shift_id = r.id where c.calendar_id = %s and (r.hour_to - r.hour_from - r.time_out) <> 0 \
            order by c.order', (str(ids[index]),))
            records_ = cr.fetchall()
            shift_days_ = [record[1] for record in records_]
            setA = set(shift_days)
            setB = set(shift_days_)
            setC = setA & setB
            if setC:
                shift_ids = {}
                shift_ids_ = {}
                for x in setC:
                    shift_ids[x] = []
                    shift_ids_[x] = []
                    shift_ids[x] = [record[0] for record in records if record[1] == x]
                    shift_ids_[x] = [record[0] for record in records_ if record[1] == x]
                    setA = set(shift_ids[x])
                    setB = set(shift_ids_[x])
                    setC = setA & setB
                    if setC:
                        return True
                    for id_main in shift_ids[x]:
                        record = self.pool.get('resource.calendar.attendance').read(cr,uid,id_main,['hour_from','hour_to'])
                        hour_from_main = record['hour_from']
                        hour_to_main = record['hour_to']
                        for id_sub in shift_ids_[x]:
                            record_ = self.pool.get('resource.calendar.attendance').read(cr,uid,id_sub,['hour_from','hour_to'])
                            hour_from_sub = record_['hour_from']
                            hour_to_sub = record_['hour_to']
                            if hour_from_main > hour_from_sub and  hour_from_main < hour_to_sub:
                                return True
                            if hour_to_main > hour_from_sub and  hour_to_main < hour_to_sub:
                                return True
                            if hour_from_main < hour_from_sub and hour_to_main > hour_from_sub:
                                return True
        return False


    def _check_date_start(self, cr, uid, ids, context=None):
        """ Checks that start date is lower than today's date """
        reads = self.read(cr, uid, ids, ['date_start'], context=context)
        for record in reads:
            if record['date_start']:
                date = datetime.datetime.strptime(record['date_start'], "%Y-%m-%d")
                date_today = datetime.date.today()
                if date.date() > date_today:
                    return False
        return True

    def _check_contract_date_start(self, cr, uid, ids, context=None):
         """ Checks that start date must be lower than company start date """
         reads = self.read(cr, uid, ids, ['date_start'])
         company_id = self.pool.get('res.users')._get_company(cr, uid)
         start_date_company = self.pool.get('res.company').read(cr, uid, company_id, ['start_date'])['start_date']
         start_date_company = datetime.datetime.strptime(start_date_company, "%Y-%m-%d").date()
         for read in reads:
             date_start = datetime.datetime.strptime(read['date_start'], "%Y-%m-%d").date()
             if date_start < start_date_company:
                 return False
         return True

    def _check_shifts(self, cr, uid, ids, context=None):
        """ Checks that sequence of shifts is not empty or the worked time is not zero """
        for obj in self.browse(cr,uid,ids):
            worked_time = self._function_get_worked_hours(cr,uid,[obj.id])[obj.id]
            if not obj.shift_ids or worked_time == 0.0:
                return False
        return True

    _constraints = [
                     (_check_date_start, 'The start date must be less than today',[]),
                     (_check_shifts, 'The sequence of shifts is empty or the worked time is zero. You must set at least one shift.',[]),
                     (_check_contract_date_start, 'The start date must be lower than start date of the company.', ['Start Date']),

                   ]

resource_calendar()

class df_hr_horary_shift(osv.osv):
    """Shifts of the working schedule"""

    _name = "df.hr.horary.shift"
    _description  = "Shifts"
    _rec_name = "shift_id"
    _columns = {
        'order': fields.integer('Order', required=True),
        'calendar_id': fields.many2one('resource.calendar','Calendar'),
        'shift_id': fields.many2one('resource.calendar.attendance','Shift',required=True),
        'hour_from': fields.related('shift_id','hour_from', string ='Work From',readonly=True),
        'hour_to': fields.related('shift_id','hour_to', string = 'Work To',readonly=True),
        'rest_time': fields.related('shift_id','rest_time', string = 'Rest Time',readonly=True),
        'time_out': fields.related('shift_id','time_out',string ='Time Out',readonly=True),
        'worked_time': fields.related('shift_id','worked_time',string ='Work time',readonly=True),
    }

    def on_change_shift(self, cr, uid, ids,shift_id, context=None):
        """ Updating several fields when user changes the shift """
        shift = self.pool.get('resource.calendar.attendance').browse(cr,uid,shift_id)
        return {'value':{
                         'hour_from':shift.hour_from,
                         'hour_to':shift.hour_to,
                         'rest_time':shift.rest_time,
                         'time_out':shift.time_out,
                         'worked_time': shift.worked_time,
                         }}

    def get_default_order(self, cr, uid, context=None):
        """ Getting dedault order """
        if 'id' in VALS or not VALS:
            if context['calendar_id']:
                return len(self.pool.get('resource.calendar').browse(cr,uid,context['calendar_id']).shift_ids) + 1
            else:
                return VALS['id'] + 1 if 'id' in VALS else 1
        else:
            return VALS[context['calendar_id']] + 1

    _defaults = {
                'calendar_id' : lambda self, cr, uid, context : context['calendar_id'] if context and 'calendar_id' in context else None,
                'order': get_default_order,
    }

    def _check_order_number(self, cr, uid, ids, context=None):
        """ Checks that order number must be greater than zero """
        reads = self.read(cr, uid, ids, ['order','calendar_id'], context=context)
        for record in reads:
            if record['order'] <= 0:
                raise osv.except_osv('Error',_('The order number must be greater than zero.'))
        return True

    _constraints = [
                     (_check_order_number, 'Error: The order number is  incorrect', ['Order']),
                   ]

df_hr_horary_shift()

class resource_calendar_attendance(osv.osv):
    """Shift for working schedules"""

    _inherit = "resource.calendar.attendance"

    def _function_worked_time_shift(self, cr, uid, ids, name=None, args=None, context=None):
        """ This function computes the amount of working time for a shift
        :return: dict of values
        """
        res = {}
        for shift in self.browse(cr, uid, ids, context=context):
            if shift.last_24_hours:
                res[shift.id] = 24.0
            else:
                today =  str(datetime.date.today())
                hours = int(math.floor(shift.hour_from))
                minutes =  int((shift.hour_from % 1)*60)
                hour_from = str(hours) + ':' + str(minutes)
                t1 = time.strptime(today +' '+ hour_from,"%Y-%m-%d %H:%M")
                date1 =  datetime.datetime(t1[0],t1[1],t1[2],t1[3],t1[4])
                hours = int(math.floor(shift.hour_to))
                minutes =  int((shift.hour_to % 1)*60)
                hour_to = str(hours) + ':' + str(minutes)
                t2 = time.strptime(today +' '+hour_to,"%Y-%m-%d %H:%M")
                date2 =  datetime.datetime(t2[0],t2[1],t2[2],t2[3],t2[4])
                date2 -=  datetime.timedelta(minutes = shift.time_out*60)
                difference = date2 - date1
                difference = float(difference.seconds/3600) + float(difference.seconds%3600)/3600
                res[shift.id] = difference
        return res

    def on_change_values_shift(self, cr, uid, ids,hour_from,hour_to,time_out, last_24_hours, context=None):
        """ This function returns the amount of working time for a shift
           :param hour_from: start time for the shift
           :param hour_to: end time for the shift
           :param time_out: rest time in the shift
           :param last_24_hours: boolean for knowing if the shift last 24 hours
           :returns: a dictionary with the field view and the value
           :rtype: dict
        """

        if last_24_hours:
            return {'value':{'worked_time':24.0,'hour_to':hour_from,'time_out':0,'rest_time': 0.0}}

        if hour_from < 0 or hour_from >= 24.0:
            raise osv.except_osv(_('Error'), _('Value incorrect for the field: Work from. Values must be greater or equal than 00:00 and less than 24:00.'))
        if hour_to <= 0 or hour_to >= 24.0:
            raise osv.except_osv(_('Error'), _('Value incorrect for the field: Work to. Values must be greater than 00:00 and less than 24:00.'))
        if time_out < 0 or time_out >= 24.0:
            raise osv.except_osv(_('Error'), _('Value incorrect for the field: Rest time. Values must be greater or equal than 00:00 and less than 24:00.'))

        today =  str(datetime.date.today())
        hours = int(math.floor(hour_from))
        minutes =  int((hour_from % 1)*60)
        hour_from = str(hours) + ':' + str(minutes)
        t1 = time.strptime(today +' '+ hour_from,"%Y-%m-%d %H:%M")
        date1 =  datetime.datetime(t1[0],t1[1],t1[2],t1[3],t1[4])
        hours = int(math.floor(hour_to))
        minutes =  int((hour_to % 1)*60)
        hour_to = str(hours) + ':' + str(minutes)
        t2 = time.strptime(today +' '+ hour_to,"%Y-%m-%d %H:%M")
        date2 =  datetime.datetime(t2[0],t2[1],t2[2],t2[3],t2[4])
        date2 -=  datetime.timedelta(minutes = time_out*60)
        difference = date2 - date1
        difference = float(difference.seconds/3600) + float(difference.seconds%3600)/3600
        return {'value':{'worked_time':difference}}

    def create(self, cr, uid, vals, context=None):
        """ Doing some validations and setting new values before creation """
        if 'last_24_hours' in  vals and vals['last_24_hours']:
            vals['hour_to'] = vals['hour_from'] if 'hour_from' in vals else 0.0
            vals['time_out'] = 0.0
        return super(resource_calendar_attendance, self).create(cr, uid,vals,context=context)

    _columns = {
        'time_out':fields.float('Time Out', required=True, help="Allowed values from 00:00 to 24:00."),
        'rest_time':fields.float('Rest Time', required=True),
        'worked_time': fields.function(_function_worked_time_shift,string='Worked Time', method=True,
                                        store = {
                                                 'resource.calendar.attendance': (lambda self,cr,uid,ids, c = None: ids, ['hour_from','hour_to','time_out'], 10),
                                                 }),
        'dayofweek': fields.selection([('0','Monday'),('1','Tuesday'),('2','Wednesday'),('3','Thursday'),('4','Friday'),('5','Saturday'),('6','Sunday')], 'Day of week',select=True),
        'calendar_id' : fields.many2one("resource.calendar", "Resource's Calendar"),
        'last_24_hours': fields.boolean('Last 24 hours',),
    }

    _defaults = {
       'calendar_id' : lambda self, cr, uid, context : context['calendar_id'] if context and 'calendar_id' in context else None,
       'hour_from' : 8.0,
       'rest_time' : 12.0,
       'hour_to' : 16.5,
       'time_out' : 0.5,
       'last_24_hours':False
    }


    _sql_constraints = [
         ('name_uniq', 'unique (name)', 'The name must be unique!'),
        ]

    def _check_rest_time(self, cr, uid, ids, context=None):
        """ Checks that the time for rest must be contained in the time of the shift """
        reads = self.read(cr, uid, ids, ['name','last_24_hours','rest_time','hour_from','hour_to','time_out' ], context=context)
        for record in reads:
           time_out = float(record['time_out'])
           if not record['last_24_hours'] and record['name'] != 'FRANCO' and (record['rest_time'] < record['hour_from'] or record['rest_time'] > record['hour_to'] or (record['rest_time'] + time_out > record['hour_to'])):
               return False
        return True

    def check_hour_to1(self, cr, uid, ids, context=None):
        """ Checks that the end time must be greater than 00:00 and less than 24:00 """
        vals = self.read(cr, uid, ids[0], ['hour_to'])
        if vals['hour_to'] >= 24.00 or vals['hour_to'] < 0.00 :
            return False
        return True

    def _check_time_out(self, cr, uid, ids, context=None):
        """ Checks that the time out must be greater or equal than 00:00 and less than 24:00 """
        vals = self.read(cr, uid, ids[0], ['time_out'])
        if vals['time_out'] >= 24.00 or vals['time_out'] < 0.00 :
            return False
        return True

    def get_shifts(self,cr, uid, work_schedule_id, date_start,date_end, context=None):
        """ This function returns the ids of the shifts between two dates(start and end)
           of the given working calendar
           :param work_schedule_id: ID of the working calendar
           :param date_start: start date if the rank
           :param date_end: end date if the rank
           :returns: a list with the shifts
           :rtype: list
        """
        date_tmp = date_start = datetime.datetime.strptime(date_start,'%Y-%m-%d')
        date_end = datetime.datetime.strptime(date_end,'%Y-%m-%d')
        ids = []
        while date_tmp <= date_end:
            shifts = get_shift_date(self,cr,uid,work_schedule_id,str(date_tmp.date()))
            if shifts:
                ids.append(shifts[0])
            date_tmp = date_tmp + timedelta(days = 1)
        return ids

    def get_quantity_shift(self,cr, uid, work_schedule_id, date_start,date_end, context=None):
        """ This function returns the quantity of shifts between two dates(start and end)
           of the given working calendar
           :param work_schedule_id: ID of the working calendar
           :param date_start: start date if the rank
           :param date_end: end date if the rank
           :returns: the quantity of shifts
           :rtype: int
        """
        return len(get_shifts(self,cr, uid, work_schedule_id, date_start,date_end, context))

    def get_quantity_hours_shift(self,cr, uid, work_schedule_id, date_start,date_end, context=None):
        """ This function returns the sum of the worked hours of the shifts between two dates(start and end)
           of the given working calendar
           :param work_schedule_id: ID of the working calendar
           :param date_start: start date if the rank
           :param date_end: end date if the rank
           :returns: the sum of the worked hours
           :rtype: int
        """
        shift_ids = get_shifts(self,cr, uid, work_schedule_id, date_start,date_end, context)
        worked_hours = 0.0
        for id in shift_ids:
            worked_hours += self.pool.get('resource.calendar.attendance').read(cr,uid,id,['worked_time'])['worked_time']
        return worked_hours

    _constraints = [
                     (_check_rest_time, 'Value incorrect for the field Rest Time. The time for rest must be contained in the time of the shift.', []),
                     (_check_time_out, 'Error! The time out must be greater or equal than 00:00 and less than 24:00', []),
                     (check_hour_to1, _('Error! The end time must be greater than 00:00 and less than 24:00'), _(['hour_to'])),
                   ]

resource_calendar_attendance()

def get_shift_date(self,cr, uid, work_schedule_id, date, context=None):
    """ This function returns the shift according to the date and working calendar given
       :param work_schedule_id: ID of the working calendar
       :param date: date
       :returns: a list with the shift
       :rtype: list
    """
    date_start = self.pool.get('resource.calendar').read(cr,uid,work_schedule_id,['date_start'])['date_start']
    date_start = datetime.datetime.strptime(date_start,'%Y-%m-%d')
    date = datetime.datetime.strptime(date,'%Y-%m-%d')
    cr.execute('select max(h.order) from df_hr_horary_shift h \
               where h.calendar_id = %d' % work_schedule_id)
    value = cr.fetchall()
    if value:
        value = value[0][0]
    if date < date_start or not value:
        return None
    seq_days = value
    diff = (date - date_start)
    seq_day = (diff.days % seq_days) + 1
    horary_shift_obj = self.pool.get('df.hr.horary.shift')
    result = horary_shift_obj.search(cr,uid,[('calendar_id','=',work_schedule_id),('order','=',seq_day)])
    shift_ids = []
    for id in result:
         shift_ids.append(horary_shift_obj.read(cr,uid,id,['shift_id'])['shift_id'][0])
    return shift_ids

def get_shifts_rank_dates(self,cr, uid, work_schedule_id, date_start, date_end, context=None):
    """ This function returns a list of shift's between a start date and end date
       :param work_schedule_id: ID of the working calendar
       :param date_start: start date if the rank
       :param date_end: end date if the rank
       :returns: a list with the shifts
       :rtype: list
    """
    date_tmp = datetime.datetime.strptime(str(date_start),'%Y-%m-%d')
    date_end = datetime.datetime.strptime(str(date_end),'%Y-%m-%d')
    shift_ids = []
    while date_tmp <= date_end:
        result = get_shift_date(self,cr,uid,work_schedule_id,str(date_tmp.date()))
        if result:
            shift_ids.append(result[0])
        date_tmp = date_tmp + timedelta(days=1)
    return shift_ids

def get_shifts_rank_dates_no_free(self,cr, uid, work_schedule_id, date_start, date_end, context=None):
    """ This function return a list of shift's except free shifts between a start date and end date
       :param work_schedule_id: ID of the working calendar
       :param date_start: start date if the rank
       :param date_end: end date if the rank
       :returns: a list with the shifts
       :rtype: list
    """

    date_tmp = datetime.datetime.strptime(str(date_start),'%Y-%m-%d')
    date_end = datetime.datetime.strptime(str(date_end),'%Y-%m-%d')
    shift_ids = []
    while date_tmp <= date_end:
        result = get_shift_date(self,cr,uid,work_schedule_id,str(date_tmp.date()))
        if result:
            worked_time = self.pool.get('resource.calendar.attendance').read(cr,uid,result[0],['worked_time'])['worked_time']
            if worked_time != 0:
                shift_ids.append(result[0])
        date_tmp = date_tmp + timedelta(days=1)
    return shift_ids

def shift_last_one_day(self,cr, uid, shift_id, context=None):
    """ This function check if the shift ends in the same day or in the next day
       :param shift_id: ID of the shift
       :returns: True if the shift ends in the same date
       :rtype: boolean
    """
    read = self.pool.get('resource.calendar.attendance').read(cr,uid,shift_id,['hour_from','worked_time','time_out'])
    hour_from = read['hour_from']
    time_out = read['time_out']
    time_out = float(time_out)/60
    worked_time = read['worked_time']
    return (hour_from + worked_time + time_out <= 24)
