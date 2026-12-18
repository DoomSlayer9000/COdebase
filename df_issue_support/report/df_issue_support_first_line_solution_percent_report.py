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
class df_issue_support_first_line_solution_percent_report(osv.osv):

    _name = 'df.issue.support.first.line.solution.percent.report'
    _description = 'Solution Percent By Level'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Id', readonly=True),
            'name':fields.char('Name', size=255, readonly=True),
            'quantity':fields.integer('Number of issues solved',
                                      readonly=True),
                        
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
          create or replace view 
            df_issue_support_first_line_solution_percent_report as (                
               select 1 as id, 
                '1er Nivel(CC)' as name, (SELECT count(issue.id)   FROM 
                 df_issue_support issue 
                 inner join df_issue_support_service_order so on issue.id=so.issue_support_id 
                 INNER JOIN df_issue i ON issue.issue_support_id = i.id
                 INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                 where so_base.name='Respuesta dada por la Base de Conocimiento'"""+ section_const + company_const + ini_date_const + end_date_const +              
                """) 
                 as quantity                    
                union
                select 2 as id, '2do Nivel' as name,
                  (SELECT count(so.id)
                  FROM df_issue_support_service_order so
                  INNER JOIN df_issue_support issue ON so.issue_support_id = issue.id 
                  INNER JOIN df_issue i ON issue.issue_support_id = i.id
                  INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                  where 
                  so_base.so_result='solved' and 
                  so_base.name<>'Respuesta dada por la Base de Conocimiento' and issue.supplier_id is null"""  + section_const + company_const + ini_date_const + end_date_const +              
                """) 
                  as quantity         
                union
                select 3 as id, '3er Nivel(Proveedor)' as name,
                  (SELECT count(so.id)
                  FROM df_issue_support_service_order so
                  INNER JOIN df_issue_support issue ON so.issue_support_id = issue.id 
                  INNER JOIN df_issue i ON issue.issue_support_id = i.id
                  INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                  where 
                  so_base.so_result='solved' and 
                  so_base.name<>'Respuesta dada por la Base de Conocimiento' and issue.supplier_id is not null"""  + section_const + company_const + ini_date_const + end_date_const +              
                """) 
                  as quantity                
       )""")
    
    def init(self, cr):
        cr.execute("""
          create or replace view 
            df_issue_support_first_line_solution_percent_report as (                
               select 1 as id, 
                '1er Nivel(CC)' as name, (SELECT count(i.id)   FROM 
                 df_issue_support i inner join df_issue_support_service_order so 
                 on i.id=so.issue_support_id 
                 INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                 where so_base.name='Respuesta dada por la Base de Conocimiento') 
                 as quantity                    
                union
                select 2 as id, '2do Nivel' as name,
                  (SELECT count(so.id)
                  FROM df_issue_support_service_order so
                  INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                  INNER JOIN df_issue_support issue ON so.issue_support_id = issue.id
                  where 
                  so_base.so_result='solved' and 
                  so_base.name<>'Respuesta dada por la Base de Conocimiento' and issue.supplier_id is null
                  ) 
                  as quantity   
                union
                select 3 as id, '3er Nivel(Proveedor)' as name,
                  (SELECT count(so.id)
                  FROM df_issue_support_service_order so
                  INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                  INNER JOIN df_issue_support issue ON so.issue_support_id = issue.id
                  where 
                  so_base.so_result='solved' and 
                  so_base.name<>'Respuesta dada por la Base de Conocimiento' and issue.supplier_id is not null
                  ) 
                  as quantity                      
       )""")

df_issue_support_first_line_solution_percent_report()
