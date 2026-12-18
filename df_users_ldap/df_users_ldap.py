##############################################################################
#    
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2013  Desoft
#
#   This module is based on openerp user_ldap and base_crypt  modules with some improvements 
#   for the ldap module merged with  base_crypt.
#   Improvements to user_ldap.
#  - The ERP database password for user is stored encrypted in database
#  - When the user is from ldap it don't allow change the password neither the login
#  - when it is changing the password of user it check password strength  (at least 6 characters with letters, digits and symbols) 
#  - it allow deactivate ldap users.
#
##############################################################################

import ldap
import logging
from ldap.filter import filter_format
import hashlib

import openerp.exceptions
import pooler
import tools
from osv import fields, osv
from openerp import SUPERUSER_ID
import re as regular_expresion
from tools.translate import _
from  openerp.service.web_services import db as WEB_SERVICE_DB 
from datetime import datetime, timedelta




magic_sha224 = '$4$'
LDAP_PASS_PATTERN = '-Ldap-'
EMPTY_PASS_FOR_LDAP = '--'

MIN_PASSWORD_STRENGTH = 4 
RE_SPECIAL_CHARS =  "[.,!,@,#,$,%,^,&,*,(,),_,~,-,:,;,<,>,=,\\[,?,/,\\\\,=,\+,{,},|,\\],\xc3]"


DATE_FORMAT_GMT = '%a, %d %b %Y %H:%M:%S GMT'

DATE_FORMAT_ISO = '%Y-%m-%d %H:%M:%S'
 
SESSION_TIME_MINUTES = 30 

 
try:
    if  tools.config['df_session_time_limit_minutes'] :
        SESSION_TIME_MINUTES = int( tools.config['df_session_time_limit_minutes'] )
                                    
except Exception, convE:
    logger = logging.getLogger(__name__)
    logger.error('Session time not in config exception: %s', convE) 
    
     



def encrypt_sha2( raw_pw ):
    result = hashlib.sha224(raw_pw.encode('utf8')).hexdigest()
    return '%s%s' %  ( magic_sha224 ,  result)
   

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

 


class CompanyLDAP(osv.osv):
    _name = 'res.company.ldap'
    _order = 'sequence'
    _rec_name = 'ldap_server'

    def get_ldap_dicts(self, cr, ids=None):
        """ 
        Retrieve res_company_ldap resources from the database in dictionary
        format.

        :param list ids: Valid ids of model res_company_ldap. If not \
        specified, process all resources (unlike other ORM methods).
        :return: ldap configurations
        :rtype: list of dictionaries
        """

        if ids:
            id_clause = 'AND id IN (%s)'
            args = [tuple(ids)]
        else:
            id_clause = ''
            args = []
        cr.execute("""
            SELECT id, company, ldap_server, ldap_server_port, ldap_binddn,
                   ldap_password, ldap_filter, ldap_base, "user", create_user,
                   ldap_tls
            FROM res_company_ldap
            WHERE ldap_server != '' """ + id_clause + """ ORDER BY sequence
        """, args)
        return cr.dictfetchall()

    def connect(self, conf):
        """ 
        Connect to an LDAP server specified by an ldap
        configuration dictionary.

        :param dict conf: LDAP configuration
        :return: an LDAP object
        """

        uri = 'ldap://%s:%d' % (conf['ldap_server'],
                                conf['ldap_server_port'])

        connection = ldap.initialize(uri)
        if conf['ldap_tls']:
            connection.start_tls_s()
        return connection

    def authenticate(self, conf, login, password):
        """
        Authenticate a user against the specified LDAP server.

        In order to prevent an unintended 'unauthenticated authentication',
        which is an anonymous bind with a valid dn and a blank password,
        check for empty passwords explicitely (:rfc:`4513#section-6.3.1`)
        
        :param dict conf: LDAP configuration
        :param login: username
        :param password: Password for the LDAP user
        :return: LDAP entry of authenticated user or False
        :rtype: dictionary of attributes
        """

        if not password:
            return False

        entry = False
        filter = filter_format(conf['ldap_filter'], (login,))
        try:
            results = self.query(conf, filter)
            if results and len(results) == 1:
                dn = results[0][0]
                conn = self.connect(conf)
                conn.simple_bind_s(dn, password)
                conn.unbind()
                entry = results[0]
        except ldap.INVALID_CREDENTIALS:
            return False
        except ldap.LDAPError, e:
            logger = logging.getLogger('orm.ldap')
            logger.error('An LDAP exception occurred: %s', e)
        return entry
        
    def query(self, conf, filter, retrieve_attributes=None):
        """ 
        Query an LDAP server with the filter argument and scope subtree.

        Allow for all authentication methods of the simple authentication
        method:

        - authenticated bind (non-empty binddn + valid password)
        - anonymous bind (empty binddn + empty password)
        - unauthenticated authentication (non-empty binddn + empty password)

        .. seealso::
           :rfc:`4513#section-5.1` - LDAP: Simple Authentication Method.

        :param dict conf: LDAP configuration
        :param filter: valid LDAP filter
        :param list retrieve_attributes: LDAP attributes to be retrieved. \
        If not specified, return all attributes.
        :return: ldap entries
        :rtype: list of tuples (dn, attrs)

        """

        results = []
        logger = logging.getLogger('orm.ldap')
        try:
            conn = self.connect(conf)
            conn.simple_bind_s(conf['ldap_binddn'] or '',
                               conf['ldap_password'] or '')
            results = conn.search_st(conf['ldap_base'], ldap.SCOPE_SUBTREE,
                                     filter, retrieve_attributes, timeout=60)
            conn.unbind()
        except ldap.INVALID_CREDENTIALS:
            logger.error('LDAP bind failed.')
        except ldap.LDAPError, e:
            logger.error('An LDAP exception occurred: %s', e)
        return results

    def map_ldap_attributes(self, cr, uid, conf, login, ldap_entry):
        """
        Compose values for a new resource of model res_users,
        based upon the retrieved ldap entry and the LDAP settings.
        
        :param dict conf: LDAP configuration
        :param login: the new user's login
        :param tuple ldap_entry: single LDAP result (dn, attrs)
        :return: parameters for a new resource of model res_users
        :rtype: dict
        """

        values = { 'name': ldap_entry[1]['cn'][0],
                   'login': login,
                   'company_id': conf['company']
                   }
        return values
    
    def get_or_create_user(self, cr, uid, conf, login, ldap_entry,
                           context=None):
        """
        Retrieve an active resource of model res_users with the specified
        login. Create the user if it is not initially found.

        :param dict conf: LDAP configuration
        :param login: the user's login
        :param tuple ldap_entry: single LDAP result (dn, attrs)
        :return: res_users id
        :rtype: int
        """
        
        user_id = False
        login = tools.ustr(login)
        cr.execute("SELECT id, active FROM res_users WHERE login=%s", (login,))
        res = cr.fetchone()
        if res:
            if res[1]:
                user_id = res[0]
            else: ## the user is authenticated in the LDAP service but is not active in the ERP
              return None
        elif conf['create_user']:
            logger = logging.getLogger('orm.ldap')
            logger.debug("Creating new OpenERP user \"%s\" from LDAP" % login)
            user_obj = self.pool.get('res.users')
            values = self.map_ldap_attributes(cr, uid, conf, login, ldap_entry)
            if conf['user']:
                user_id = user_obj.copy(cr, SUPERUSER_ID, conf['user'],
                                        default={'active': True,'is_ldap': True , 'password': LDAP_PASS_PATTERN  })
                user_obj.write(cr, SUPERUSER_ID, user_id, values)
            else:
                user_id = user_obj.create(cr, SUPERUSER_ID, values)
        return user_id
    
    

    _columns = {
        'sequence': fields.integer('Sequence'),
        'company': fields.many2one('res.company', 'Company', required=True,
            ondelete='cascade'),
        'ldap_server': fields.char('LDAP Server address', size=64, required=True),
        'ldap_server_port': fields.integer('LDAP Server port', required=True),
        'ldap_binddn': fields.char('LDAP binddn', size=64,
            help=("The user account on the LDAP server that is used to query "
                  "the directory. Leave empty to connect anonymously.")),
        'ldap_password': fields.char('LDAP password', size=64,
            help=("The password of the user account on the LDAP server that is "
                  "used to query the directory.")),
        'ldap_filter': fields.char('LDAP filter', size=256, required=True),
        'ldap_base': fields.char('LDAP base', size=64, required=True),
        'user': fields.many2one('res.users', 'Model User',
            help="Model used for user creation"),
        'create_user': fields.boolean('Create user',
            help="Create the user if not in database"),
        'ldap_tls': fields.boolean('Use TLS',
            help="Request secure TLS/SSL encryption when connecting to the LDAP server. "
                 "This option requires a server with STARTTLS enabled, "
                 "otherwise all authentication attempts will fail."),
    }
    _defaults = {
        'ldap_server': '127.0.0.1',
        'ldap_server_port': 389,
        'sequence': 10,
        'create_user': True,
    }

CompanyLDAP()


class res_company(osv.osv):
    _inherit = "res.company"
    _columns = {
        'ldaps': fields.one2many(
            'res.company.ldap', 'company', 'LDAP Parameters'),
    }
res_company()


class users(osv.osv):
    
    def get_pw( self, cr, uid, ids, name, args, context ):
       return   dict.fromkeys(ids, '') 
    
# this function is called before change the password to  say if the password is acceptable   
    def check_password_strength(self , password):
        
         if not  password or  len(password) < 6 :
             return 0 
         if  password == EMPTY_PASS_FOR_LDAP  :
             return MIN_PASSWORD_STRENGTH * 2
   
      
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
          
    ## this function is called  when the user change the password .. or the admin change it 
    def  set_encrypt_pw(self , cr, uid, id   ,  field_name,  field_value ,arg, context=None):
    
      
        if field_value:
            if uid == id:
                
                # To change their own password users must use the client-specific change password wizard,
                # so that the new password is immediately used for further RPC requests, otherwise the user
                # will face unexpected 'Access Denied' exceptions.
                raise osv.except_osv(_('Operation Canceled'), _('Please use the change password wizard (in User Preferences or User menu) to change your own password.'))
            
  
            if field_value == EMPTY_PASS_FOR_LDAP :
                cr.execute('update res_users set password=%s ,is_ldap =%s  where id=%s', (LDAP_PASS_PATTERN ,True , int(id)))
            else:
                cr.execute('SELECT  login  FROM res_users WHERE id=%s   ', (id,))
                login = cr.fetchone()[0]
                if not login:
                    raise openerp.exceptions.AccessDenied()
            
            if len(field_value) < 6:
                
                raise osv.except_osv( _('Operation Canceled'), _('Please use at least 6 chars for the password.'))
            else:
                if  self. check_password_strength(field_value) < MIN_PASSWORD_STRENGTH :
                    raise osv.except_osv( _('Operation Canceled'),   _('Please use a strong  password letter digits and simbols.') )
            
            encrypted = encrypt_sha2(self.concat_login_password(login, field_value)) 
              
            cr.execute('UPDATE res_users SET password=%s WHERE id=%s', (encrypted, int(id)))
            
        del field_value
        
    
    
#-- openerp data 
    _name = "res.users"
    _inherit = "res.users"
    
    _columns = {
                'is_ldap':  fields.boolean(string='Ldap User',    
                  help= "The user and password are taken from LDap service. In the ERP only assign access right",
             ),
                'new_password': fields.function(get_pw, fnct_inv= set_encrypt_pw , type='char',
                 size=64, string='Password', invisible=True,
                 store=False ,required=False , help="Specify a value only when creating a user or if you're changing the user's password ",
                       ),
                
                'expiration_date' : fields.datetime('Expiration Date' , invisible=True ), 
               
                }
    
    _defaults = {
        'password' : '',
        'context_lang': 'en_US',
        'active' : True,
        'is_ldap' : False,
         'menu_tips': False
    }
    
    def concat_login_password(self,login, upassword):
        return "%s|%s" % (login, upassword) 
    
        
    def my_erp_login (self, db, login, upassword):
        if not upassword:
            return False
        cr = None 
        return_id = None 
        cr = pooler.get_db(db).cursor()
        
        try:
            to_password =   encrypt_sha2( self.concat_login_password(login, upassword)).encode('utf-8')
            
            
            ##-- for test print " login %s -- %s "  %(login , to_password  );
            
            cr.execute("""SELECT id from res_users
                          WHERE login=%s AND password=%s AND  ( is_ldap =%s OR is_ldap is null) 
                                AND active FOR UPDATE NOWAIT""",
                       (tools.ustr(login), tools.ustr( to_password ) ,False))
            res = cr.fetchone()
             
            exp_date_dt = datetime.now( ) + timedelta(minutes = SESSION_TIME_MINUTES )
            exp_date    = _get_date_string(exp_date_dt, DATE_FORMAT_ISO)
            
            if( res ) : 
                return_id = res[0] 
                cr.execute("""UPDATE res_users  SET date = now() AT TIME ZONE 'UTC'  , expiration_date =%s
                         WHERE id = %s """, (  exp_date  ,   (int(return_id) )    ))
                cr.commit()
                
            # except Exception, igg:
            
            # print igg
             
            
       
        finally:
            if cr is not None:
                cr.close()
            return  return_id
        
        return False
                

    
   
    def check_super(self, passwd):
        encrypted  =hashlib.md5(hashlib.sha224( passwd.encode('utf8') ).hexdigest()) .hexdigest()
        if  encrypted == tools.config['admin_passwd']:
            return True
        else:
            raise openerp.exceptions.AccessDenied()

   # use this for check the streng of password only  .. do not encrypt password here 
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
                #raise osv.except_osv( _('Operation Canceled'), _('Please use at least 6 chars for the password.'))
            else:
                if  self. check_password_strength(new_passwd) < MIN_PASSWORD_STRENGTH :
                    return False
                    #raise osv.except_osv( _('Operation Canceled'),   _('Please use a strong  password letter digits and simbols.') )
            
        return self.write(cr, uid, uid, {'password': new_passwd})
     
        raise osv.except_osv(_('Warning!'), _("Setting empty passwords is not allowed for security reasons!"))
    
    
     
    def login(self, db, login, password):
        user_id = self.my_erp_login(db, login, password)
        if user_id:
            ## --limpiar la cachee
            self_uid_cache_db=  self._uid_cache.setdefault(db, {}) 
            if self_uid_cache_db  :
                now_date = datetime.now() 
                #  (not (type(self_uid_cache_db[user_id])   is str))  or
                return_false = None
                if(  len(self_uid_cache_db .keys())!=0 and self_uid_cache_db [user_id] and  type(self_uid_cache_db [user_id] ) is  dict  ) :
                    return_false =  (self_uid_cache_db[user_id] and   self_uid_cache_db [user_id] ['expires'] and     self_uid_cache_db [user_id] ['expires'] < now_date)
                      
                self._uid_cache.setdefault(db, {})[user_id] = None
                
                if return_false:    
                        return False 
                
                
            return user_id
        
        
        cr = pooler.get_db(db).cursor()
        ldap_obj = pooler.get_pool(db).get('res.company.ldap')
        for conf in ldap_obj.get_ldap_dicts(cr):
            entry = ldap_obj.authenticate(conf, login, password)
            if entry:
                user_id = ldap_obj.get_or_create_user(
                    cr, SUPERUSER_ID, conf, login, entry)
                if user_id:
                    self_uid_cache_db=  self._uid_cache.setdefault(db, {}) 
                    if  self_uid_cache_db  :
                        now_date = datetime.now( )  
                        # ( not (type(self_uid_cache_db[user_id])   is str ) )  or 
                        return_false = None
                        if(  len(self_uid_cache_db .keys())!=0 and self_uid_cache_db [user_id] and  type(self_uid_cache_db [user_id] ) is not str ) :
                            return_false = ( self_uid_cache_db[user_id] and self_uid_cache_db [user_id] ['expires']  and  self_uid_cache_db [user_id] ['expires'] < now_date )
                              
                        self._uid_cache.setdefault(db, {})[user_id] =None
                        
                        if  return_false :
                                return False
                        
                         
                             
                    exp_date_dt = datetime.now( ) + timedelta(minutes = SESSION_TIME_MINUTES )
                    exp_date    = _get_date_string(exp_date_dt, DATE_FORMAT_ISO)
                    cr.execute('UPDATE res_users SET date=now()  , expiration_date =%s WHERE '
                               'login=%s', ( exp_date, tools.ustr(login) ))
                    cr.commit()
                    break
        cr.close()
        ##-- clear cache ..
       
 
        return user_id
    
    #-- check user in openeerp users module ... transformed for security
    def my_erp_check(self, db, cr, uid, upasswd):
        """Verifies that the given (uid, password) pair is authorized for the database ``db`` and
           raise an exception if it is not. it check if the user must authenticate width Ldap"""
       
            
       
       
        if not upasswd:
            # empty passwords disallowed for obvious security reasons
            raise openerp.exceptions.AccessDenied()
        
        
        
        now_date = datetime.now( )  
        
        uid_cache_db_for_uid = self._uid_cache.get(db, {}).get(uid) 
        exp_date_dt = datetime.now( ) + timedelta(minutes = SESSION_TIME_MINUTES )
        
        if( uid_cache_db_for_uid and  type(uid_cache_db_for_uid ) is not dict  and   uid_cache_db_for_uid == upasswd  ) :
                cache_data  =   {'password':  upasswd ,'expires': exp_date_dt }
                self._uid_cache.setdefault(db, {})[uid] = cache_data
                return 
        
        if uid_cache_db_for_uid  and  uid_cache_db_for_uid['password']  == upasswd :
            if(uid_cache_db_for_uid ['expires'] < now_date):
            # raise openerp.exceptions.AccessDenied() -- Session timeout
                cr.execute("UPDATE res_users SET  session_id = NULL  WHERE id=%s ", (     int(uid) , ))
                cr.commit() 
                raise osv.except_osv( _('Session expired'),   _('Please close the current session, It has expired. The inactivity time limit was exceeded') )
              
                
            else:
                uid_cache_db_for_uid['expires'] =  exp_date_dt
                # cr.execute("UPDATE res_users SET  expiration_date =%s  WHERE id=%s ", (  exp_date ,  int(uid)  ))
                return   
        
        ##-- pass when no data in cache 
        cr.execute('SELECT  login  FROM res_users WHERE id=%s   AND active=%s AND (  is_ldap=%s OR is_ldap is null)  ',
                    (int(uid) , True ,False ))
        login  = None
        fetch =  cr.fetchone()
        if fetch   :
            login =  fetch[0]
             
        if not login:
            raise openerp.exceptions.AccessDenied()
        
        
        to_password = encrypt_sha2( self.concat_login_password(login,  upasswd)).encode('utf-8')
        
        cr.execute(' SELECT count(1)  FROM res_users WHERE id=%s AND  password=%s AND (  is_ldap=%s OR is_ldap is null) AND   expiration_date > %s',
                    (int(uid) , to_password , False, _get_date_string( now_date , DATE_FORMAT_ISO)  ))
        
        res = cr.fetchone()[0]
        if not res:
            raise openerp.exceptions.AccessDenied()
        
        exp_date_dt = now_date  + timedelta(minutes = SESSION_TIME_MINUTES ) 
        cache_data =  {'password':  upasswd ,'expires': exp_date_dt } 
            
        if self._uid_cache.has_key(db):
            ulist = self._uid_cache[db]
            ulist[uid] = cache_data  
        else:
            self._uid_cache[db] = {uid:cache_data}
        ##-- update expiration date 
        exp_date    = _get_date_string(exp_date_dt, DATE_FORMAT_ISO)
        cr.execute("UPDATE res_users SET  expiration_date =%s  WHERE id=%s ", (  exp_date ,  int(uid)  ))
        
         
       


    def check(self, db, uid, passwd):
        
        cr_closed =False
        try:
            cr = pooler.get_db(db).cursor()
            try:
                return self.my_erp_check(db, cr, uid, passwd)
            except openerp.exceptions.AccessDenied:
                pass
    
            now_date = datetime.now( )  
            
            exp_date_dt = now_date  + timedelta(minutes = SESSION_TIME_MINUTES ) 
            
            
            cr.execute('SELECT login FROM res_users WHERE id=%s AND active=%s AND is_ldap = %s AND expiration_date > %s',
                       (int(uid), True,True , _get_date_string( now_date  , DATE_FORMAT_ISO)  ))
            res = cr.fetchone()
            if res:
                ldap_obj = pooler.get_pool(db).get('res.company.ldap')
                cache_data =  {'password':  passwd ,'expires': exp_date_dt } 
                for conf in ldap_obj.get_ldap_dicts(cr):
                    if ldap_obj.authenticate(conf, res[0], passwd):
                        
                        self._uid_cache.setdefault(db, {})[uid] = cache_data
                        #cr.execute("UPDATE res_users SET  expiration_date =%s  WHERE id=%s ", (  exp_date_dt ,  int(uid)  ))
                        cr.close()
                        cr_closed =True
                        return True
        finally:
            if not cr_closed :
                cr.close()
        
        raise openerp.exceptions.AccessDenied()
    
    
    def _update_users_password_now(self, cr, context=None):
            
            _logger = logging.getLogger('openerp')
            _logger.info("-- Installing module df_user_security for LDAP  --- " )
            _logger.info("- Begin databse password encryption -" )
            
            ##-- for test  print "Executing _update_users_password_now (self, cr, context=None):"
            old_commit = cr.commit 
            cr.autocommit(False)
            cr.execute('SELECT id,login,password     FROM res_users WHERE password<> %s AND password NOT LIKE %s', ( LDAP_PASS_PATTERN , "%s%s" %( magic_sha224 ,"%"),));
            
            list_of_users =  cr.fetchall()
            
            crypt_password =''
            for id, ulogin,upassword  in list_of_users:
                crypt_password=encrypt_sha2( self.concat_login_password(ulogin,  upassword )).encode('utf-8')
                cr.execute('UPDATE res_users SET password=%s WHERE id=%s', (crypt_password, int(id)))
                _logger.info("- Encrypting password for user %s  (id-->%s ) --",ulogin, id  )
            
                
            cr.commit();
            _logger.info("- End databse password encryption  -"    )
            cr.autocommit(old_commit)
            return  bool( True)
        
users()


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
