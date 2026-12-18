##############################################################################
#    
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2013  Desoft
#
#   This module is based on openerp  base_crypt  module  with some improvements 
# 
# ------
#
# Implements encrypting  for user password , allow session expires by time and only one session opened by user 
#  Improvements and differences with base_crypt module
#  - The hash function used for encrypt the password is sha2 ( sha224 ) from python hashlibs no the magic md5 as base_crypt
#  - The hash is made with login and password so  if two users have the same password theirs hashes are different
#  - Check of  password strength (at least 6 characters with letters, digits and symbols)  for changing or setting a password
#   
#

from osv import fields, osv
from service import security
from string import ascii_letters, digits
from tools.translate import _
import hashlib
import pooler
import pytz
import tools
import openerp
import openerp.exceptions
import logging
from datetime import datetime, timedelta
import re as regular_expresion

 
 
 

 

#from openerp.tools import rpc
 
 
magic_sha224 = '$4$'
 
 

DATE_FORMAT_GMT = '%a, %d %b %Y %H:%M:%S GMT'

DATE_FORMAT_ISO = '%Y-%m-%d %H:%M:%S'

MODULE_NAME = 'df_user_security'
SESSION_TIME_MINUTES = 30 
MIN_PASSWORD_STRENGTH = 4 
RE_SPECIAL_CHARS = u"[.,!,@,#,$,%,^,&,*,(,),_,~,-,:,;,<,>,=,\\[,?,/,\\\\,=,\+,{,},|,\\],\xc3]"  


try:
    if  tools.config['df_session_time_limit_minutes'] :
        SESSION_TIME_MINUTES = int( tools.config['df_session_time_limit_minutes'] )
                                    
except Exception, convE:
    logger = logging.getLogger(__name__)
    logger.error('Session time not in config exception: %s', convE) 
        
def sh224crypt(  password,  magic=magic_sha224):
    
    result = hashlib.sha224(password.encode('utf8')).hexdigest()
    
    return '%s%s' %  ( magic,  result)


def short_hash( text ):
    return hashlib.sha1( text.encode('utf8')).hexdigest()

def encrypt_sha2( raw_pw ):
    
    return sh224crypt(raw_pw, magic_sha224)

#------------------------------------------------------------------------------------------------
#------------------------
#  usefull functions from WEB page 
#  http://www.zbeanztech.com/blog/how-restrict-multiple-logins-user-openerp-0
#------------------------
#------------------------------------------------------------------------------------------------

 

 
 
 

#--- for operations with dateTime  
#from datetime import datetime, timedelta
#x = datetime.now() + timedelta(seconds=3)
#x += timedelta(seconds=3)  
# date(2010,12,31)+relativedelta(months=+1)
#  datetime.date(2011, 1, 31)
#
#$ date(2010,12,31)+relativedelta(months=+2)
#  datetime.date(2011, 2, 28)
#import mx.DateTime as dt
#
##6 Months
#dt.now()+dt.RelativeDateTime(months=6)
##result is '2009-08-13 16:28:00.84'
#
##6*30 days
#dt.now()+dt.RelativeDateTime(days=30*6)
##result is '2009-08-12 16:30:03.3 

def _get_date_string(date_obj, date_format): 

    date_string = None 

    if date_obj: 

        date_string = date_obj.strftime(date_format)

    return date_string

 

def _get_date_obj(date_string, date_format):

    date_obj = None

    if date_string:

        date_obj = datetime.datetime.strptime(date_string, date_format)

    return date_obj

 

def get_date_obj(date_string):

    return _get_date_obj(date_string, DATE_FORMAT_GMT)

 

def _get_local_time_in_gmt():

    current_gmt_date = datetime.datetime.now(pytz.timezone('GMT'))

    current_gmt_date_string = _get_date_string(current_gmt_date, DATE_FORMAT_GMT)

    current_date = _get_date_obj(current_gmt_date_string, DATE_FORMAT_GMT)

    return current_date

 

 
            
class users(osv.osv):
    _name="res.users"
    _inherit="res.users"
    
    # Add handlers for 'input_pw' field.
     
    def concat_login_password(self,login, upassword):
        return "%s|%s" % (login.lower(), upassword) 
    

    
    
    

    def get_pw( self, cr, uid, ids, name, args, context ):
        return   dict.fromkeys(ids, '') 
    
    
    
    ## this function is called  when the user change the password .. or the admin change it 
    def  set_encrypt_pw(self , cr, uid, id   ,  field_name,  field_value ,arg, context=None):
    
      
        if field_value:
            if uid == id:
                # To change their own password users must use the client-specific change password wizard,
                # so that the new password is immediately used for further RPC requests, otherwise the user
                # will face unexpected 'Access Denied' exceptions.
                 raise osv.except_osv(_('Operation Canceled'), _('Please use the change password wizard (in User Preferences or User menu) to change your own password.'))
  
            cr.execute('SELECT  login  FROM res_users WHERE id=%s   ', (id,))
            login = cr.fetchone()[0]
            if not login:
                cr.close() 
                raise openerp.exceptions.AccessDenied()
            
            if   len(field_value) < 6:
                
                 raise osv.except_osv(_('Operation Canceled'), _('Please use at least 6 chars for the password.'))
            else:
                if   check_password_strength(field_value) < MIN_PASSWORD_STRENGTH :
                    
                    raise osv.except_osv(_('Operation Canceled'),  _('Please use a strong  password letter digits and simbols.') )
            
            
            encrypted = encrypt_sha2(self.concat_login_password(login, field_value)) 
            
            cr.execute('update res_users set password=%s where id=%s', (encrypted, int(id)))
         #   cr.close() 
        del field_value
    
    
  
    _columns = {
        # The column size could be smaller as it is meant to store a hash, but
        # an existing column cannot be down sized; thus we use the original
        # column size.
        'new_password': fields.function(get_pw, fnct_inv= set_encrypt_pw , type='char',
            size=64, string='Password', invisible=False,  
            help="Specify a value only when creating a user or if you're changing the user's password ",
            store=False  ),
                 
        'expiration_date' : fields.datetime('Expiration Date' , invisible=True ), 
        
        
    }
  
    def login(self, db, login, upassword):
        if not upassword:
            return False
        cr = None 
        return_id = None 
        
        cr = pooler.get_db(db).cursor()
       
        
         
        try:
            # autocommit: our single request will be performed atomically.
            # (In this way, there is no opportunity to have two transactions
            # interleaving their cr.execute()..cr.commit() calls and have one
            # of them rolled back due to a concurrent access.)
            # We effectively unconditionally write the res_users line.
            # cr.autocommit(True)
            # Even w/ autocommit there's a chance the user row will be locked,
            # in which case we can't delay the login just for the purpose of
            # update the last login date - hence we use FOR UPDATE NOWAIT to
            # try to get the lock - fail-fast
            to_password =   encrypt_sha2( self.concat_login_password(login, upassword)).encode('utf-8')
            exp_date_dt = datetime.now( ) + timedelta(minutes = SESSION_TIME_MINUTES )
            exp_date    = _get_date_string(exp_date_dt, DATE_FORMAT_ISO)
            
            ##-- for test print " login %s -- %s "  %(login , to_password  );
            
            cr.execute("""SELECT id from res_users  WHERE login=%s AND password=%s AND active FOR UPDATE NOWAIT""",
                       (tools.ustr(login), tools.ustr( to_password )))
            res = cr.fetchone()
            message = None
            if( res ) :
                return_id = res[0] 
                cr.execute("""UPDATE res_users  SET date = now() AT TIME ZONE 'UTC'  , expiration_date =%s
                             WHERE id = %s """,
                       (  exp_date  ,   (int(return_id) )    ))
                cr.commit()
                message = _("User '%s' has been login to system.") % (login,)
            else:
                message = _("User '%s' has FAIL to enter  login information.") % (login,)
                
            self.pool.get('res.log').create(cr, 1,
                {
                    'name': message,
                    'res_model': self._name,
                    'secondary': False,
                    'res_id':  return_id if return_id else 1 ,
                },
                   context={}
                )
                
            cr.commit()
                
       # except Exception, igg:
            # Failing to acquire the lock on the res_users row probably means
            # another request is holding it. No big deal, we don't want to
            # prevent/delay login in that case. It will also have been logged
            # as a SQL error, if anyone cares.
            #            cr.execute("""SELECT id from res_users
            #                          WHERE login=%s AND password=%s
            #                                AND active""",
            #                       ( login.encode('utf-8') ,  to_password  ))
            # print igg
             
            
        finally:
            
            
            if cr is not None:
                cr.close()
            if return_id :
                self_uid_cache_db=  self._uid_cache.setdefault(db, {}) 
                user_id  =  return_id 
                cache_for_uid = None if not self_uid_cache_db else  self_uid_cache_db .get(user_id) 
                return_false = None 
                if  self_uid_cache_db  :
                    now_date = datetime.now( ) 
                    if(  cache_for_uid and    type(cache_for_uid  ) is  dict  ) :
                        return_false =  cache_for_uid ['expires']  and   cache_for_uid ['expires'] < now_date
                         
                    self._uid_cache.setdefault(db, {})[user_id] =None
                    if return_false:    
                        return False
                        
                return  user_id
        return False

    
    def check_super(self, passwd):
        encrypted  =hashlib.md5(hashlib.sha224( passwd.encode('utf8') ).hexdigest()) .hexdigest()
        if   encrypted == tools.config['admin_passwd']:
            return True
        else:
            raise openerp.exceptions.AccessDenied()


    def check(self, db, uid, upasswd):
        """Verifies that the given (uid, password) pair is authorized for the database ``db`` and
           raise an exception if it is not."""
       
            
       
       
        if not upasswd:
            # empty passwords disallowed for obvious security reasons
            raise openerp.exceptions.AccessDenied()
        
        
        now_date = datetime.now( )  
        
        cache_db_for_uids = self._uid_cache.get(db, {}) 
        cache_for_the_uid    = None if not cache_db_for_uids  else cache_db_for_uids.get(uid )
        

        exp_date_dt = now_date + timedelta(minutes = SESSION_TIME_MINUTES )
        
        
        if( cache_for_the_uid is  not None  and (  type(cache_for_the_uid) is not dict  and     cache_for_the_uid == upasswd)  ) :
            cache_db_for_uids [uid]  =   {'password':  upasswd ,'expires': exp_date_dt }
            return  
            
         
        if  cache_for_the_uid  and cache_for_the_uid['password'] ==  upasswd :
            if( cache_for_the_uid  ['expires'] < now_date):
                # raise openerp.exceptions.AccessDenied()
                cr = pooler.get_db(db).cursor()
                cr.autocommit(True)
                cr.execute("UPDATE res_users SET  session_id = NULL  WHERE id=%s ", (     int(uid) , ))
                cr.execute(""" SELECT  login from res_users  WHERE id=%s""",(uid,)   )
                t_login = cr.fetchone() 
                pool = pooler.get_pool(db).get( 'res.log')
                if(t_login ) :
                     user_login = t_login[0]
                     try:
                         pool.create(cr, 1,  {
                                        'name':  _("Session Time (%s  MIN) for user '%s' has been expired.") % (SESSION_TIME_MINUTES, user_login,),
                                        'res_model': 'res.users',
                                        'secondary': False,
                                        'res_id': uid ,
                                    },
                                       context={})
                         cr.commit()
                     except Exception, myE:
                         _logger = logging.getLogger('openerp')
                         _logger.info(("Session Time (%s  MIN) for user '%s' has been expired.") % (SESSION_TIME_MINUTES, user_login,)  )
                         ign=None   
                      
                cr.close()
                raise osv.except_osv( _('Session expired'),   _('Please close the current session, It has expired. The inactivity time limit was exceeded') )
            else:
                
                # cr = pooler.get_db(db).cursor()
                
                #  exp_date    = _get_date_string(exp_date_dt, DATE_FORMAT_ISO)
                cache_db_for_uids  [uid]  =   {'password':  upasswd ,'expires': exp_date_dt }  
                time_diff_sec = ( exp_date_dt -  cache_for_the_uid  ['expires']   ).total_seconds()
                if( time_diff_sec > (3 * 60)  ):
                    exp_date    = _get_date_string(exp_date_dt, DATE_FORMAT_ISO)
                    cr = None
                    try:
                        cr = pooler.get_db(db).cursor()
                        cr.execute("UPDATE res_users SET  expiration_date =%s  WHERE id=%s ", (  exp_date ,  int(uid)  ))
                    except Exception:
                        myerror = {}
                    finally:
                        if cr :
                            try:
                                cr.close()
                            except Exception:
                                ign=None
                        
                return
        
        cr = pooler.get_db(db).cursor()
        
        try:
            cr.execute('SELECT  login  FROM res_users WHERE id=%s   AND active=%s',
                        (int(uid) , True))
            fetch  = cr.fetchone()
            login  =  fetch[0] if fetch  else None 
           
            
            if not login :
                raise openerp.exceptions.AccessDenied()
            
            to_password = encrypt_sha2( self.concat_login_password(login,  upasswd)).encode('utf-8')
            
            cr.execute('SELECT count(1)  FROM res_users WHERE id=%s AND  password=%s AND expiration_date > %s',
                        (int(uid) , to_password ,_get_date_string( now_date , DATE_FORMAT_ISO)  ))
            res = cr.fetchone()[0]
            if not res:
                raise openerp.exceptions.AccessDenied()
            
            exp_date_dt = now_date  + timedelta(minutes = SESSION_TIME_MINUTES ) 
            cache_data =  {'password':  upasswd ,'expires': exp_date_dt } 
          
            if self._uid_cache.has_key(db):
                ulist = self._uid_cache[db]
                ulist[uid] = cache_data  
            else:
                self._uid_cache[db] = {uid:cache_data }
            
            ##-- update expiration date 
             
            
            exp_date    = _get_date_string(exp_date_dt, DATE_FORMAT_ISO)
            # cr.execute("UPDATE res_users SET  expiration_date =%s  WHERE id=%s ", (  exp_date ,  int(uid)  ))
         
        finally:
            cr.close()
    
    



    # use this for check the streng of password    .. 
    ## this function is called  when the user change the password 
    def change_password(self, cr, uid, old_passwd, new_passwd, context=None):
        """Change current user password. Old password must be provided explicitly
        to prevent hijacking an existing user session, or for cases where the cleartext
        password is not used to authenticate requests.
        
        :return: True
        :raise: openerp.exceptions.AccessDenied when old password is wrong
        :raise: except_osv when new password is not set or empty
        """
        self.check(cr.dbname, uid, old_passwd)
        if new_passwd:
            if   len(new_passwd) < 6:
               return False
               # raise osv.except_osv(  _('Error') , _('Please use at least 6 chars for the password.'))
             
            else:
                if    check_password_strength( new_passwd ) < MIN_PASSWORD_STRENGTH :
                    return False
                 #   raise osv.except_osv(_('Error'),  _('Please use a strong  password letter digits and simbols.') )
        
            cr.execute('SELECT  login  FROM res_users WHERE id=%s   ', (uid,))
            login = cr.fetchone()[0]
            encrypted = encrypt_sha2(self.concat_login_password(login, new_passwd)) 
            cr.execute('update res_users set password=%s where id=%s', (encrypted, int(uid)))
            
            return True
     
        raise osv.except_osv(_('Warning!'), _("Setting empty passwords is not allowed for security reasons!"))
    
    
    def _update_users_password_now(self, cr, context=None):
            
            _logger = logging.getLogger('openerp')
            _logger.info("-- Installing module df_user_security %s ---",  _get_date_string(  datetime.now( ) ,'%d-%m-%Y %H:%M:%S') )
            _logger.info("- Begin databse password encryption -" )
            
            ##-- for test  print "Executing _update_users_password_now (self, cr, context=None):"
            old_commit = cr.commit 
            cr.autocommit(False)
            cr.execute('SELECT id,login,password    FROM res_users WHERE password NOT LIKE %s', ( "%s%s" %( magic_sha224 ,"%"),));
            
            list_of_users =  cr.fetchall()
            
            crypt_password =''
            for id, ulogin,upassword  in list_of_users:
                crypt_password=encrypt_sha2( self.concat_login_password(ulogin,  upassword )).encode('utf-8')
                cr.execute('UPDATE res_users SET password=%s WHERE id=%s', (crypt_password, int(id)))
                _logger.info("- Encrypting password for user %s  (id-->%s ) --",ulogin, id  )
            
                
            cr.commit();
            _logger.info("- End databse password encryption  %s-", _get_date_string(  datetime.now( ) ,'%d-%m-%Y %H:%M:%S') )
            cr.autocommit(old_commit)
            return  bool( True)
        
# this function is called before change the password to  say if the password is acceptable   
def check_password_strength(  password):
    
        if not  password or  len(password) < 6 :
            return 0 
      
        score = 1 
        ## at least 1 digit
        if regular_expresion.search('[0-9]', password):
            score = score + 1
        
        ##   1 lower char it give a point and one upper char  
        lowers = 0 
        if regular_expresion.search('[a-z]', password) :
            score = score + 1
            lowers = 1
        ## 1 upper char   it give a point and if exists a lower char it give a  point extra
        if  regular_expresion.search('[A-Z]', password):
            score = score + 1 + lowers 
           
        if regular_expresion.search(    RE_SPECIAL_CHARS   , password):
            score = score + 2
          
          
        return  score 
 

    

users() 
