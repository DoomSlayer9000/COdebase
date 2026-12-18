'''
Created on 21/08/2012

@author: kalandraka
'''
from osv import fields, osv
from osv.osv import except_osv
from tools.translate import _
import time

class df_issue_support_case_escalate_wizard(osv.osv_memory):
    _name = "df.issue.support.case.escalate.wizard"
    _description = "Wizard for Escalate Support Issues"
    
       
    def _get_departments( self, cr, uid, context=None ):
        if context==None:
            context={}
        obj=self.pool.get('df.issue.configuration')
        conf_ids=obj.search(cr,uid, [] , context=context)
        conf_obj=obj.browse(cr,uid,conf_ids, context={})[0]
        work_team_ids=[]        
        work_team_category=[conf_obj.work_team_category_id.id] 
        work_team_ids.append(work_team_category)     
          
        par_section_id =context['section_id']
        section_ids = self.pool.get('crm.case.section').search(cr,
            uid, [('parent_id', '=', par_section_id),('category_id', 'in', work_team_ids)
                                  ])
        #('category', '=', 'support')
        departments = self.pool.get('crm.case.section').browse(cr, uid,
                                                          section_ids)    
        return [(r['id'], r['name']) for r in departments]
    
    
    def do_escalate(self, cr, uid, ids,context=None):
        
        if context['selected_dept'] != False:
            my_issue_id=context['issue_id']
            my_level = context['level']+1
            data={'section_id': context['selected_dept'],'state':'open', 'level':my_level}
            self.pool.get('df.issue.support').write(cr, uid, [my_issue_id],data, context)  
            
            
            # Cerrando orden de servico abierta al escalar                
        
            order_id = self.pool.get('df.issue.support.service.order').search(cr, uid, 
                        [ ('state', '=', 'open'),('issue_support_id', 'in',
                                                       [my_issue_id])])  

            for servi_order in self.pool.get('df.issue.support.service.order').browse(cr,uid,
                                                         order_id, context):
                                               
                    self.pool.get('df.issue.support.service.order').write(cr, uid,
                                                               [servi_order.id],
                                {'so_result': 'unsolved', 'state': 'closed', 
                                'date_end': time.strftime('%Y-%m-%d %H:%M:00')},
                                                                        context)
                    
            # Enviando correo a los miembros del equipo de trabajo
            section_ids = self.pool.get('crm.case.section').search(cr, uid, [('id', '=', context['selected_dept'])])
            objSection = self.pool.get('crm.case.section').browse(cr,uid,section_ids, context={})[0]
            
            users_to_email = []
            if objSection:
                for member in objSection.member_ids:
                    if member.user_email:
                        users_to_email.append(member.user_email)
                if users_to_email.__len__() > 0:      
                    issue_ref = self.pool.get('df.issue.support').read(cr, uid, my_issue_id, ['ref'], context=context)['ref']       
                    self.send_request(cr,uid,issue_ref,context,users_to_email)
                else:
                    raise osv.except_osv(_('Users have not assigned a valid e-mail address.'),_('Go to settings module and set it.'))     
            else:    
                raise osv.except_osv(_('Users have not assigned a valid Work Team.'),_('Go to settings module and set it.'))
                
            if context['create_so']:
                return {
                      'name': _('Service Order'),
                      'view_type': 'form',
                      'view_mode': 'form',
                      'res_model': 'df.issue.support.service.order',
                      'action':'action_issue_support_service_order',
                      'type': 'ir.actions.act_window',
                      'target': 'new'
                   }
         
            else:
                return {'type':'ir.actions.act_window_close'}
        else:
            raise except_osv(('Report Message'),
                             "You must select a valid work team before escalate an issue !!") 
            
    def send_request(self,cr,uid,par,context,to_applicant = None):
        
        msj = _('New Incident in your Work Team: '+par) 
        self.send_mail(cr, uid,context, msj,to_applicant)
        return True   
    
    def send_mail(self,cr,uid,context,msj,to_applicant = None):
        
        group_obj = self.pool.get('res.groups')
        cat_obj = self.pool.get('ir.module.category')
        cat_id = cat_obj.search(cr,uid,[('name','=','Administration')])[0]
        if not to_applicant:
            groups_ids = group_obj.search(cr,uid,[('name','=','Access Rights'),('category_id.id','=',cat_id)])
            groups_records = group_obj.browse(cr,uid,groups_ids)
            users_to_email = []
            for gr in groups_records:
                for usr in gr.users:
                    if usr.user_email and usr.user_email not in users_to_email:
                        users_to_email.append(usr.user_email)
        else:
            users_to_email = to_applicant
        if users_to_email.__len__() == 0:
            raise osv.except_osv(_('Users have not assigned a valid e-mail address.'),_('Go to settings module and set it.'))
        mail_server = self.pool.get('ir.mail_server')
        mail_smtp_id = mail_server.search(cr,uid,[])
        
        mail_smtp_user = mail_server.browse(cr,uid,mail_smtp_id[0]).smtp_user
        #mail_smtp_host = mail_server.browse(cr,uid,mail_smtp_id[0]).smtp_host.split('.', 1)[1]
        #user = '%s@%s' % (mail_smtp_user, mail_smtp_host)
        user = mail_smtp_user    
        
        msj_body = mail_server.build_email(user, users_to_email,_("Contact Center"),msj,subtype='html')
        mail_server.send_email(cr,uid,msj_body)               
   
    _columns = {        
        'section_id': fields.selection(_get_departments,'Choose Work Team'),
        'create_service_order':fields.boolean('Create service order')
     }    
   
    

df_issue_support_case_escalate_wizard()
