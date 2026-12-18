'''
Created on 18/05/2012

@author: reynaldo

'''
from osv import fields, osv
from tools.translate import _
import datetime
import math
import time
import re
from df_hr_base.df_hr_utils import _check_unique

def rest_dates(str_date_start,str_date_end):
    '''
        This function returns the difference in hours between two date
        :param str_date_start: first date
        :param str_date_end: second date
        :returns: difference
        :rtype: float
    '''
    today =  str(datetime.date.today())
    hours = int(math.floor(str_date_start))
    minutes =  int((str_date_start % 1)*60)
    hour_from = str(hours) + ':' + str(minutes)
    t1 = time.strptime(today +' '+ hour_from,"%Y-%m-%d %H:%M")
    date_start =  datetime.datetime(t1[0],t1[1],t1[2],t1[3],t1[4])
    hours = int(math.floor(str_date_end))
    minutes =  int((str_date_end % 1)*60)
    hour_to = str(hours) + ':' + str(minutes) 
    t2 = time.strptime(today +' '+hour_to,"%Y-%m-%d %H:%M")
    date_end =  datetime.datetime(t2[0],t2[1],t2[2],t2[3],t2[4]) 
    difference = date_end - date_start    
    return  float(difference.seconds/3600) + float(difference.seconds%3600)/3600 
     
     
class df_hr_classifier_nocturnal_rank(osv.osv):
    '''Ranks for the nocturnal reports record'''
    
    _name = "df.hr.classifier.nocturnal.rank"
    _description = "Nocturnal Rank"
    
    def _function_get_hours(self, cr, uid, ids, name, args=None, context=None):
        res = {}
        for obj in self.browse(cr, uid, ids, context=context):
            res[obj.id] = rest_dates(obj.initial_time,obj.end_time)
        return res
            
    _columns = {
        'name': fields.char('Name', size=32, required=True,),
        'initial_time': fields.float("Initial Time", size=64, required=True, help="Time must be in [HH:MM] Format"),
        'end_time': fields.float("End Time", size=64, required=True, help="Time must be in [HH:MM] Format"),
        'rank_tax': fields.float('Rank Tax', required=True),
        'hours': fields.function(_function_get_hours,string='Hours', method=True,
                                        store = {
                                                 'df.hr.classifier.nocturnal.rank': (lambda self,cr,uid,ids, c = None: ids, ['initial_time','end_time'], 10),
                                                 }),
    }


    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]

    def on_change_time(self, cr, uid, ids, initial_time, end_time, context=None):
        if initial_time < 0 or initial_time > 24:
            raise osv.except_osv('Error', 'Value incorrect for the Initial Time. Allowed values in rank [0-24]')
        if end_time < 0 or end_time > 24:
            raise osv.except_osv('Error', 'Value incorrect for the End Time. Allowed values in rank [0-24]')
        return {'value':{'hours': rest_dates(initial_time,end_time)}}

    def _check_rank(self, cr, uid, ids, context=None):

        reads = self.read(cr, uid, ids, ['rank_tax'], None)
        for record in reads:
            rank_tax = record['rank_tax']
            if rank_tax <= 0:
                return False
        return True


    _constraints = [
                    (_check_rank, 'Value incorrect for the field Rank Tax.', []),
                   ]

    _defaults = {
        'initial_time': 19.0,
        'end_time': 23.0,
        'rank_tax': 0.0,
    }

df_hr_classifier_nocturnal_rank()

 


