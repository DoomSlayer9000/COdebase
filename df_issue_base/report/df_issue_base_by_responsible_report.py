# -*- coding: utf-8 -*-
'''
Created on Jun 10, 2011.

@author: Desoft SSP
'''
from osv import osv
from osv import fields

class df_issue_base_by_responsible_report(osv.osv):

    _name = 'df.issue.base.by.responsible.report'
    _description = 'Issue by Responsible'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Responsible Id', readonly=True),
            'number':fields.integer('Number of issues solved', readonly=True),
            'responsible':fields.char('Responsible', size=255, readonly=True),
        }
    
    def init(self, cr):
        cr.execute("""
            create or replace view df_issue_base_by_responsible_report as (
                
                SELECT 
                res.id as id,                 
                count(serv.id) as number,
                res.name as responsible
                FROM df_issue_base_service_order serv 
                    INNER JOIN df_issue_service_order_base base_serv ON serv.issue_service_order_id = base_serv.id
                    INNER JOIN df_issue_base issue ON serv.issue_base_id = issue.id 
                    INNER JOIN hr_employee ON base_serv.responsible_employee_id = hr_employee.id  
                    INNER JOIN resource_resource res ON hr_employee.resource_id=res.id    
                
                GROUP BY res.id, responsible            
                             
       )""")

df_issue_base_by_responsible_report()
