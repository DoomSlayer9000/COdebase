# -*- coding: utf-8 -*-
'''
Created on Jun 10, 2011.

@author: Desoft SSP
'''
from osv import osv
from osv import fields

'''
 Open ERP Model    
'''
class df_issue_support_orders_verified_report(osv.osv):

    _name = 'df.issue.support.orders.verified.report'
    _description = 'Orders Verified Percent'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Id', readonly=True), 
            'name':fields.char('Name', size=255, readonly=True),          
            'quantity':fields.integer('Number of orders verified', readonly=True),          
                        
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
            ini_date_const = " AND i.solution_date >= to_timestamp('"+ str(context['initial_date']+" 00:00:00")+"','YYYY-MM-DD HH24:MI:SS.ms')"
        if context['end_date']:
            end_date_const = " AND i.solution_date <= to_timestamp('"+ str(context['end_date']+ " 24:00:00") +"','YYYY-MM-DD HH24:MI:SS.ms')"
        cr.execute("""
            create or replace view df_issue_support_orders_verified_report as (                
                select 1 as id, 
                'Verificadas' as name, 
                  (SELECT count(df_issue_service_verification.id)
                  FROM df_issue_service_verification
                  INNER JOIN df_issue_support_service_order serv ON df_issue_service_verification.service_order_id = serv.id
                  INNER JOIN df_issue_support issue ON serv.issue_support_id = issue.id 
                  INNER JOIN df_issue i ON issue.issue_support_id = i.id WHERE i.state='done' """ + section_const + company_const + ini_date_const + end_date_const +              
                """) as quantity                    
                union
                select 2 as id, 
                'Sin verificar' as name,
                  (SELECT count(serv.id)
                  FROM df_issue_support_service_order serv
                  INNER JOIN df_issue_service_order_base base ON serv.issue_service_order_id = base.id
                  INNER JOIN df_issue_support issue ON serv.issue_support_id = issue.id 
                  INNER JOIN df_issue i ON issue.issue_support_id = i.id                  
                  where base.so_result like 'solved' and serv.id not in (SELECT df_issue_service_verification.service_order_id
                  FROM df_issue_service_verification
                  INNER JOIN df_issue_support_service_order serv ON df_issue_service_verification.service_order_id = serv.id
                  INNER JOIN df_issue_support issue ON serv.issue_support_id = issue.id 
                  INNER JOIN df_issue i ON issue.issue_support_id = i.id WHERE i.state='done'""" + section_const + company_const + ini_date_const + end_date_const +              
                """)""" + section_const + company_const + ini_date_const + end_date_const +              
                """ ) as quantity                         
       )""")
    
    def init(self, cr):
        cr.execute("""
            create or replace view df_issue_support_orders_verified_report as (                
                select 1 as id, 
                'Verificadas' as name, 
                  (SELECT count(id)
                  FROM df_issue_service_verification
                  ) as quantity                    
                union
                select 2 as id, 
                'Sin verificar' as name,
                  (SELECT count(id)
                  FROM df_issue_support_service_order serv                  
                  where serv.id not in (SELECT service_order_id
                  FROM df_issue_service_verification
                  )) as quantity                         
       )""")

df_issue_support_orders_verified_report()
