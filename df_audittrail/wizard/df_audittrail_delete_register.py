# -*- coding: utf-8 -*-

"""
Created on Jun 12, 2014

@author: Ballate
"""

import time
import tools
import base64
import os
import random
from osv import osv, fields
from tools.translate import _
from datetime import datetime, timedelta


class df_audittrail_log(osv.osv_memory):
    """
    For Audittrail Log
    """
    _name = 'df.audittrail.log'
    _description = "Audittrail Log"
        
    _columns = {
      'date_delete': fields.date('Date', select=True),
      'delete_audit_rule': fields.boolean('Delete Audit Rule', help="Check to delete the logs of audit rule"),
      'delete_res_log': fields.boolean('Delete Client Log', help="Check to delete the logs of client")
    }
    
    
    def delete_logs(self, cr, uid, ids, context=None):
        
        list_audit_log_delete=[]
        list_res_log_delete=[]
        res = {}
        object_read = self.read(cr, uid, ids, ['date_delete','delete_audit_rule','delete_res_log'], context=context)  
        
        if object_read[0]['delete_audit_rule'] == True and object_read[0]['delete_res_log'] == False:        
            if object_read[0]['date_delete'] == False:
                raise osv.except_osv(_('Warning!'), _('You must select a date.'))                       
            list_logs= self.pool.get('audittrail.log').search(cr, uid,[])            
            for log in self.pool.get('audittrail.log').browse(cr, uid,list_logs):
                create_date = log.timestamp 
                list_split = create_date.split(" ")
                if list_split[0]<= object_read[0]['date_delete']:
                    list_audit_log_delete.append(log.id)    
            if list_audit_log_delete:
                self.pool.get('audittrail.log').unlink(cr, uid,list_audit_log_delete)            
                user = self.pool.get('res.users').browse(cr, uid,[uid])[0].name
                message = _("The user '%s' has deleted the logs to date '%s'.") % (user,object_read[0]['date_delete'])
                self.log(cr, uid, list_audit_log_delete[0], message)
                res['type'] = ''
                return res 
            else:
                raise osv.except_osv(_('Warning!'), _('Not exist logs equals or previous to the indicated date.'))
                
        if object_read[0]['delete_res_log'] == True and object_read[0]['delete_audit_rule'] == False:        
            if object_read[0]['date_delete'] == False:
                raise osv.except_osv(_('Warning!'), _('You must select a date.'))                       
            list_logs= self.pool.get('res.log').search(cr, uid,[])            
            for log in self.pool.get('res.log').browse(cr, uid,list_logs):
                create_date = log.create_date 
                list_split = create_date.split(" ")
                if list_split[0]<= object_read[0]['date_delete']:
                    list_res_log_delete.append(log.id)    
            if list_res_log_delete:
                self.pool.get('res.log').unlink(cr, uid,list_res_log_delete)            
                user = self.pool.get('res.users').browse(cr, uid,[uid])[0].name
                message = _("The user '%s' has deleted the logs to date '%s'.") % (user,object_read[0]['date_delete'])
                self.log(cr, uid, list_res_log_delete[0], message)
                res['type'] = ''
                return res 
            else:
                raise osv.except_osv(_('Warning!'), _('Not exist logs equals or previous to the indicated date.'))
            
        if object_read[0]['delete_res_log'] == True and object_read[0]['delete_audit_rule'] == True:        
            if object_read[0]['date_delete'] == False:
                raise osv.except_osv(_('Warning!'), _('You must select a date.'))                       
            list_res_logs= self.pool.get('res.log').search(cr, uid,[])      
            list_audittrail_logs= self.pool.get('audittrail.log').search(cr, uid,[])      
            
            for log in self.pool.get('res.log').browse(cr, uid,list_res_logs):                
                create_date = log.create_date 
                list_split = create_date.split(" ")
                if list_split[0]<= object_read[0]['date_delete']:
                    list_res_log_delete.append(log.id)  
                    
            for log in self.pool.get('audittrail.log').browse(cr, uid,list_audittrail_logs):
                create_date = log.timestamp 
                list_split = create_date.split(" ")
                if list_split[0]<= object_read[0]['date_delete']:
                    list_audit_log_delete.append(log.id)       
                      
            if list_res_log_delete and list_audit_log_delete:
                a= self.pool.get('res.log').unlink(cr, uid,list_res_log_delete)
                b= self.pool.get('audittrail.log').unlink(cr, uid,list_audit_log_delete)             
                user = self.pool.get('res.users').browse(cr, uid,[uid])[0].name
                if a:
                    message1 = _("The user '%s' has deleted the Client Logs to date '%s'.") % (user,object_read[0]['date_delete'])
                if b:
                    message2 = _("The user '%s' has deleted the Audit Rule logs to date '%s'.") % (user,object_read[0]['date_delete'])
                self.log(cr, uid, list_res_log_delete[0], message1)
                self.log(cr, uid, list_audit_log_delete[0], message2)
                res['type'] = ''
                return res
            if not list_res_log_delete and list_audit_log_delete:
                self.pool.get('audittrail.log').unlink(cr, uid,list_audit_log_delete)             
                user = self.pool.get('res.users').browse(cr, uid,[uid])[0].name
                message = _("The user '%s' has deleted the Audit Rule logs to date '%s'.") % (user,object_read[0]['date_delete'])
                self.log(cr, uid, list_audit_log_delete[0], message)
                res['type'] = ''
                return res  
            if list_res_log_delete and not list_audit_log_delete:
                self.pool.get('res.log').unlink(cr, uid,list_res_log_delete)            
                user = self.pool.get('res.users').browse(cr, uid,[uid])[0].name
                message = _("The user '%s' has deleted the Client Logs to date '%s'.") % (user,object_read[0]['date_delete'])
                self.log(cr, uid, list_res_log_delete[0], message)
                res['type'] = ''
                return res
            else:
                raise osv.except_osv(_('Warning!'), _('Not exist logs equals or previous to the indicated date.'))

        else:
            raise osv.except_osv(_('Warning!'), _('You must select a type logs to delete.'))
        

df_audittrail_log()


