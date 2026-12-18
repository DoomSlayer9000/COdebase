#!/usr/bin/env python
# -*- coding: utf-8 -*-
import hashlib
import pytz 
import datetime
import sys, setuptools ,os
  
 
def sh224crypt(  password ):
    result = hashlib.sha224(password.encode('utf8')).hexdigest()
    return  hashlib.md5( result).hexdigest() 

date_obj =  datetime.datetime.now()
DF ='%d-%m-%Y  %H:%M:%S '
TXT   = u"""Este utilitario le permitirá escribir la encriptar la clave de
 administración que se pone en el fichero de configuración de OpenERP.
 Usted escribirá la clave y el utilitario le escribirá la línea que tiene que
 escribir en el fichero de configuración de OpenERP."""

ARGS_TXT= "Forma de Uso \r\n %s <password> \r\n"

def is_password_with_strength(password):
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
        
        if not  regular_expresion.search(RE_SPECIAL_CHARS   , password):
            return  False
          
          
        return  True 
    
def short_hash( text ):
    return hashlib.sha1( text.encode('utf8')).hexdigest()

 

 
cl_args = None
if(  len  (sys.argv) >=2  ):
    cl_args = sys.argv[1].strip()
else:
    print TXT 
    print "-------------------------------"
    print ARGS_TXT %(sys.argv[0] )
    sys.exit();

 
 

if __name__ == "__main__":
    print "--- --- --- --- %s  --- --- --- --- " %( date_obj. strftime(DF ))
    print  TXT 
    if( not is_password_with_strength(cl_args)) :
        print "====================================================================="
        print "La clave no cumple con las restricciones de seguridad  necesarias"
        print "- La clave debe tener letras mayusculas y minusculas, numeros y caracteres especiales "
        print "   ejemplo: !@#QAz123 "
        print " --- --- --- --- --- --- --- --- --- --- --- --- "
        
    else:
         print "Encriptando la Clave \"%s\" " % ( cl_args )
         print "--- --- --- --- --- --- --- --- --- --- --- ---" 
         print  "\r\n  admin_passwd = %s \r\n  "  % ( sh224crypt( cl_args ))
         print "--- --- --- --- %s  --- --- --- --- " %(  datetime.datetime.now(). strftime(DF  ))


 
