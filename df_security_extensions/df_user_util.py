'''
Created on Jun 18, 2013

@author: Shaka
'''
import openerp.pooler as pooler
from openerp import SUPERUSER_ID
import datetime
import logging
import tools
import addons
import os
from tools.translate import _
 
SESSION_TIME_MINUTES = 30
try:
    if tools.config.get('df_session_time_limit_minutes', None):
        SESSION_TIME_MINUTES = int(tools.config['df_session_time_limit_minutes'])
except Exception, convE:
    logger = logging.getLogger(__name__)
    logger.error('Error when trying to get session minutes limit. Exception: %s', convE)

def _get_user_details(db, uid):
    if uid:
        pool = pooler.get_pool(db).get('res.users')
        cr = pooler.get_db(db).cursor()
        cr.autocommit(True)
        result = pool.read(cr, SUPERUSER_ID, uid)
        cr.close()
        return result
    return None

def _get_user_object(db, uid):
    if uid:
        pool = pooler.get_pool(db).get('res.users')
        cr = pooler.get_db(db).cursor()
        cr.autocommit(True)
        result = pool.browse(cr, SUPERUSER_ID, uid, None)
        return result
    return None

def _update_user_data(db, uid, data):
    if uid:
        pool = pooler.get_pool(db).get('res.users')
        cr = pooler.get_db(db).cursor()
        cr.autocommit(True)
        pool.write(cr, SUPERUSER_ID, uid, data)
        cr.close()

def _clear_session(db, uid):
    if uid:
        _update_user_data(db, uid, {'session_id': None, 'last_login': None})
        
        try:    
            cr=None
            pool = pooler.get_pool(db).get( 'res.log')
            cr = pooler.get_db(db).cursor()
            cr.execute(""" SELECT  login from res_users  WHERE id=%s""",(uid,)   )
            t_login = cr.fetchone() 
          
            if(t_login ) : 
                        user_login = t_login[0]
                        cr.autocommit(True)
                        pool.create(cr, 1,  {
                                    'name':  _("User '%s' has been logout from System.") % (user_login,),
                                    'res_model': 'res.users',
                                    'secondary': False,
                                    'res_id': uid ,
                                },
                                   context={})
                      
                        
        except Exception:
            ign=None     
        finally:
            if(cr ):
                try:
                    cr.close()
                except Exception:
                    ign=None   
                  
                
                  
                 
     
         
        
def _set_session(db, req, uid):
    if uid:
        query = "select (now() at time zone 'UTC')::timestamp"
        cr = pooler.get_db(db).cursor()
        cr.autocommit(True)
        cr.execute(query)
        result = cr.fetchone()
        cr.close()
        _update_user_data(db, uid, {'session_id': req.session_id, 'last_login' : result[0]})

def _is_loged_in_on_different_session(db, uid, current_session_id):
    if uid:
        user_data = _get_user_details(db, uid)
        stored_session_id = user_data.get('session_id', None)
        if stored_session_id and stored_session_id != current_session_id:
            return True
    return False

def _is_old_session(db, uid):
    if uid:
        user_data = _get_user_object(db, uid)
        #query = "SELECT   (now() at time zone 'UTC')::timestamp  "
        query = "SELECT  TO_CHAR( (now() at time zone 'UTC')::timestamp ,'YYYY-mm-dd HH24:MI:SS.ms' ) "
        cr = pooler.get_db(db).cursor()
        cr.autocommit(True)
        cr.execute(query)
        result = cr.fetchone()
        cr.close()
        current_time = datetime.datetime.strptime(result[0], "%Y-%m-%d %H:%M:%S.%f")
        if user_data.last_login:
            last_session_set = datetime.datetime.strptime(user_data.last_login, "%Y-%m-%d %H:%M:%S.%f") 
        else: 
            last_session_set = (current_time - datetime.timedelta(minutes = SESSION_TIME_MINUTES * 2 + 1))
        limit = last_session_set + datetime.timedelta(minutes = SESSION_TIME_MINUTES * 2)
        return limit < current_time
    return True

def _is_loged_in(db, uid):
    if uid:
        user_data = _get_user_details(db, uid)
        if user_data.get('session_id', None) and not _is_old_session(db, uid):
            return True
    return False
