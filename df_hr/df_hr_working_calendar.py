# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
from tools.translate import _
import time
import datetime
from datetime import timedelta

class res_company(osv.osv):
    """ Class that inherits from original class of company to add new fields
    according to our solution.
    """
    _inherit = "res.company"

    def _get_years(self,cr,uid,context=None):
        """ Returns a list of tuples conatining last ten years including current year """
        res = []
        i = datetime.date.today().year-10
        while i <= datetime.date.today().year:
            res.append(tuple((str(i),str(i))))
            i = i + 1
        return res

    _columns = {
        'year': fields.selection(_get_years,'Year',required=True),
        'date_from': fields.date('Date From'),
        'saturday_type': fields.selection([('first_sat_not_workable','First Saturday Not Workable'),('first_sat_workable','First Saturday Workable')],'Type',required=True),
        'public_holiday_day_ids': fields.many2many('df.hr.classifier.day.off','df_hr_company_working_calendar_day','company_id','day_id','Public Holiday Days'),
    }

    def on_change_year(self, cr, uid, ids, year, date, context=None):
        """ Updates the date from at view when user changes the year """
        t = time.strptime(date,'%Y-%m-%d')
        date = datetime.date(int(year),t[1],t[2])
        date = str(date)
        return {'value':{'date_from':date}}

    _defaults = {
        'year': lambda self, cr, uid, c: str(datetime.date.today().year),
        'saturday_type':'first_sat_workable',
        'date_from': lambda self, cr, uid, c: str(datetime.date(datetime.date.today().year,1,1))
    }

    def _check_date(self, cr, uid, ids, context=None):
        """ Checks that year is valid """
        reads = self.read(cr, uid, ids, ['date_from','year'], context=context)
        for record in reads:
            if int(record['year']) != time.strptime(record['date_from'],'%Y-%m-%d')[0] :
               return False
        return True

    _constraints = [
                     (_check_date, 'The year of the date from  field is incorrect.', []),
                   ]

    def get_workable_not_workable_saturdays(self,cr, uid, company_id, year,context = None):
        ''' This function returns all the free saturdays in the year for a company
           and all the not free saturdays in the year for a company
           :param company_id: ID of the company
           :param year: year
           :returns: a dictionary with two keys not_workable_saturdays and workable_saturdays
           :rtype: dict
        '''
        free_saturdays = []
        not_free_saturdays = []
        public_holiday_days = []
        fist_sat = None
        res = {'not_workable_saturdays':free_saturdays,'workable_saturdays':not_free_saturdays}
        company =  self.browse(cr,uid,company_id)
        if company.public_holiday_day_ids:
            for day in company.public_holiday_day_ids:
                t = time.strptime(day.name,"%Y-%m-%d")
                date =  datetime.datetime(t[0],t[1],t[2])
                public_holiday_days.append(date)

        fist_sat = company.date_from
        #Searching for the first Saturday of the year
        while fist_sat.weekday() != 5:
            fist_sat = fist_sat + timedelta(days=1)

        if company.saturday_type == 'first_sat_not_workable':
            free_saturdays.append(fist_sat)
            first_sat_workable = fist_sat + timedelta(days = 7)
            not_free_saturdays.append(first_sat_workable)
            while fist_sat.year == datetime.date.today().year:
                  first_sat = fist_sat + timedelta(days = 14)
                  if fist_sat.year == datetime.date.today().year and fist_sat not in public_holiday_days:
                      free_saturdays.append(fist_sat)
                  first_sat_workable = first_sat_workable + timedelta(days = 7)
                  if first_sat_workable.year == datetime.date.today().year and first_sat_workable not in public_holiday_days:
                      not_free_saturdays.append(first_sat_workable)
        else:
            first_sat_workable = fist_sat
            not_free_saturdays.append(first_sat_workable)
            first_sat = first_sat_workable + timedelta(days = 7)
            free_saturdays.append(first_sat)
            while first_sat_workable.year == datetime.date.today().year:
                  first_sat_workable = first_sat_workable + timedelta(days = 14)
                  if first_sat_workable.year == datetime.date.today().year and first_sat_workable not in public_holiday_days:
                      not_free_saturdays.append(first_sat_workable)
                  first_sat = first_sat + timedelta(days = 7)
                  if first_sat.year == datetime.date.today().year and first_sat not in public_holiday_days:
                      free_saturdays.append(first_sat)
        res['not_workable_saturdays']  = free_saturdays
        res['workable_saturdays'] = not_free_saturdays
        return res

    def  workable_days(self,cr, uid, company_id, year, date_start, date_end):
        ''' This function returns a list of the workable days in the rank date_start - date_end
           :param company_id: ID of the company
           :param year: year
           :param date_start: start date of the rank
           :param date_end: end date of the rank
           :returns: a list of workable days
           :rtype: list
        '''
        workable_days = []
        if isinstance(date_start,(str, unicode)):
            t = time.strptime(date_start,"%Y-%m-%d")
            date_start =  datetime.date(t[0],t[1],t[2])
        if isinstance(date_end,(str, unicode)):
            t = time.strptime(date_end,"%Y-%m-%d")
            date_end =  datetime.date(t[0],t[1],t[2])
        while date_start <= date_end:
            if not self.is_not_workable(cr,uid,company_id,year,date_start):
                workable_days.append(date_start)
            date_start= date_start + timedelta(days=1)
        return workable_days

    def  workable_days_amount(self,cr, uid, company_id, year, date_start, date_end):
        ''' This function returns the amount of workable days of the rank date_start - date_end
           :param company_id: ID of the company
           :param year: year
           :param date_start: start date of the rank
           :param date_end: end date of the rank
           :returns: amount of workable days
           :rtype: int
        '''
        return len(self.workable_days(cr, uid, company_id, year,date_start, date_end))

    def is_day_off(self,cr, uid, company_id, year,date, context=None):
        ''' This function returns if the date is a day off or not
           :param company_id: ID of the company
           :param year: year
           :param date: date
           :returns: True or False if the date is a day off
           :rtype: boolean
        '''
        if  isinstance(date,(str, unicode)):
            t = time.strptime(date,"%Y-%m-%d")
            date =  datetime.date(t[0],t[1],t[2])
        #Searching the public holidays days
        if self.browse(cr,uid,company_id).public_holiday_day_ids:
            for day in self.browse(cr,uid,company_id).public_holiday_day_ids:
                t = time.strptime(day.name,"%Y-%m-%d")
                date_ =  datetime.date(t[0],t[1],t[2])
                if date == date_:
                    return True
        return False

    def is_not_workable(self,cr, uid, company_id, year,date, context=None):
        ''' This function return if the date is workable or not
           :param company_id: ID of the company
           :param year: year
           :param date: date
           :returns: True if date is not workable or False if it is
           :rtype: boolean
        '''
        #Searching the public holidays days
        company = self.browse(cr,uid,company_id)
        type = company.saturday_type
        date_from = datetime.datetime.strptime(company.date_from,'%Y-%m-%d')
        if self.is_day_off(cr,uid,company_id,year,date):
            return True

        if  isinstance(date,(str, unicode)):
            t = time.strptime(date,"%Y-%m-%d")
            date =  datetime.date(t[0],t[1],t[2])

        if  isinstance(year,(str, unicode)):
            year = int(year)
        #Sunday
        if date.weekday() == 6:
            return True
        #Saturday
        if date.weekday() == 5:
             #Searching for the first Saturday of the year
             if date_from:
                 fist_sat_year = date_from
             else:
                 fist_sat_year = datetime.date(year,1,1)
             while fist_sat_year.weekday() != 5:
                 fist_sat_year= fist_sat_year + timedelta(days=1)

             #Searching the free saturdays
             if type and type == 'first_sat_not_workable':
                 while fist_sat_year.year == year:
                     if date == fist_sat_year:
                         return True
                     fist_sat_year = fist_sat_year + timedelta(days = 14)
                 return False
             #Searching the not free saturdays
             else:
                 while fist_sat_year.year == year:
                     if date == fist_sat_year:
                         return False
                     fist_sat_year = fist_sat_year + timedelta(days = 14)
                 return True
        return False

res_company()
