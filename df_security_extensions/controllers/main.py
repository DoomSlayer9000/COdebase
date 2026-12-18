
import tools
import openerp
import sys
import functools
import logging 
from osv import osv
from  df_base_tools import wraptools

def change_to_encrypt_admin_password():
    from tools.translate import _
    import xmlrpclib
    import operator
    import openerp.addons.web.common as common 
    openerpweb = common.http 
   
    import  openerp.service.security as erp_security 
    
    ##-- this method is for redefine the function check_super in  openerp/service/security  
    ##  is a function  alone, not a function in a class
    
    @wraptools.replaces(openerp.service.security.check_super)      
    def security_check_super(  passwd):
        import hashlib
       
        encrypted = hashlib.md5(hashlib.sha224(passwd.encode('utf8')).hexdigest()).hexdigest()
        in_config = tools.config['admin_passwd']
        if  encrypted  == in_config:
            return True
        else:
            raise openerp.exceptions.AccessDenied()
    
   # this function is called before change the password to  say if the password is acceptable   
    def is_password_with_strength(  password):
        import re as regular_expresion
        RE_SPECIAL_CHARS = u"[.,!,@,#,$,%,^,&,*,(,),_,~,-,:,;,<,>,=,\\[,?,/,\\\\,=,\+,{,},|,\\],\xc3]"  
        if not  password or  len(password) < 6 :
            return  False
      
       
        ## at least 1 digit
        if not  regular_expresion.search('[0-9]', password):
            return  False
           
        
        ##   1 lower char it give a point and one upper char  
        if not   regular_expresion.search('[a-z]', password) :
            return  False
            
        if not  regular_expresion.search('[A-Z]', password):
            return  False 
        
        if not  regular_expresion.search(    RE_SPECIAL_CHARS   , password):
            return  False
          
          
        return  True 
    
    ##-- this method is for redefine the function change_admin_password   in openerp/service/web_services class db 
    ##  is a function  alone not a function in a class
    def web_service_exp_change_admin_password(self, new_password):
        import hashlib
        encrypted  =hashlib.md5(hashlib.sha224(new_password.encode('utf8') ).hexdigest()) .hexdigest()
        tools.config['admin_passwd'] = encrypted 
        tools.config.save()
        return True
    
    
    
    from  openerp.service.web_services import db as WEB_SERVICE_DB 
    setattr(WEB_SERVICE_DB, 'exp_change_admin_password', web_service_exp_change_admin_password)   
   
# -- Este metodo intercepta  el pasword de admin a cambiar para ver su fueerza ...

    @openerpweb.jsonrequest 
    def  web_controller_main_database_change_password(self, req, fields):
        old_password, new_password = operator.itemgetter(
            'old_pwd', 'new_pwd')(
                dict(map(operator.itemgetter('name', 'value'), fields)))
        tmp = _   ("Warning Weak password. Please use at least 6 chars for the" + 
                     " password and use a strong password (letter digits and simbols). ")   
        if( not is_password_with_strength ( new_password ) ):
             return {'error': tmp, 'title': _('Change Password error') } 
         
        try:
            return req.session.proxy("db").change_admin_password(old_password, new_password)
        except xmlrpclib.Fault, e:
            if e.faultCode and e.faultCode.split(':')[0] == 'AccessDenied':
                return {'error': e.faultCode, 'title': 'Change Password'}
        return {'error': 'Error, password not changed !', 'title': 'Change Password'}
    
    import openerp.addons.web.controllers.main  as MAINCONTROLLER_WEB 
    setattr(MAINCONTROLLER_WEB.Database, 'change_password', web_controller_main_database_change_password)    
     
        
          
change_to_encrypt_admin_password()    
     
     
