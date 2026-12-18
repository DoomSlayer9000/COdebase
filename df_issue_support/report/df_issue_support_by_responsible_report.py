# -*- coding: utf-8 -*-
'''
Created on Jun 10, 2011.

@author: Desoft SSP
'''
from osv import osv
from osv import fields

class df_issue_support_by_responsible_report(osv.osv):

    _name = 'df.issue.support.by.responsible.report'
    _description = 'Issue by Responsible'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Responsible Id', readonly=True),
            'number':fields.integer('Number of issues solved', readonly=True),
            'responsible':fields.char('Responsible', size=255, readonly=True),
        }
    
    def update_data(self, cr, context=None):
        section_const = ""
        company_const = ""
        ini_date_const = ""
        end_date_const = ""
        if context['section_id']:
            section_const = " AND i.section_id = " + str(context['section_id'])
        if context['company_id']:
            company_const = " AND i.company_id = " + str(context['company_id'])
        if context['initial_date']:
            ini_date_const = " AND w.date_end >= to_timestamp('"+ str(context['initial_date']+" 00:00:00")+"','YYYY-MM-DD HH24:MI:SS.ms')"
        if context['end_date']:
            end_date_const = " AND w.date_end <= to_timestamp('"+ str(context['end_date']+ " 24:00:00") +"','YYYY-MM-DD HH24:MI:SS.ms')"
        cr.execute("""
            create or replace view df_issue_support_by_responsible_report as (
                SELECT 
                res.id as id,                 
                count(res.id) as number,
                res.name as responsible
                FROM  df_issue_support_service_order serv
                    INNER JOIN df_issue_service_order_base base_serv ON serv.issue_service_order_id = base_serv.id
                    INNER JOIN df_issue_support issue ON serv.issue_support_id = issue.id 
                    INNER JOIN df_issue i ON issue.issue_support_id = i.id
                    INNER JOIN df_work_order w ON w.id = base_serv.work_order_id
                    INNER JOIN hr_employee ON base_serv.responsible_employee_id = hr_employee.id  
                    INNER JOIN resource_resource res ON hr_employee.resource_id=res.id
                WHERE base_serv.so_result = 'solved' """ + company_const + ini_date_const + end_date_const + section_const +              
                """ GROUP BY res.id, responsible   
       )""")
    
    def init(self, cr):
        cr.execute("""
            create or replace view df_issue_support_by_responsible_report as (
                
                SELECT 
                res.id as id,                 
                count(res.id) as number,
                res.name as responsible
                FROM  df_issue_support_service_order serv
                    INNER JOIN df_issue_service_order_base base_serv ON serv.issue_service_order_id = base_serv.id
                    INNER JOIN df_issue_support issue ON serv.issue_support_id = issue.id 
                    INNER JOIN df_issue i ON issue.issue_support_id = i.id
                    INNER JOIN df_work_order w ON w.id = base_serv.work_order_id
                    INNER JOIN hr_employee ON base_serv.responsible_employee_id = hr_employee.id  
                    INNER JOIN resource_resource res ON hr_employee.resource_id=res.id               
                GROUP BY res.id, responsible            
                             
       )""")

df_issue_support_by_responsible_report()
