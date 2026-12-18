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
class df_issue_base_first_line_solution_percent_report(osv.osv):

    _name = 'df.issue.base.first.line.solution.percent.report'
    _description = 'First Line Solution Percent'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Id', readonly=True),
            'name':fields.char('Name', size=255, readonly=True),
            'quantity':fields.integer('Number of issues solved in first level',
                                      readonly=True),
                        
        }
    
    def init(self, cr):
        cr.execute("""
          create or replace view 
            df_issue_base_first_line_solution_percent_report as (                
               select 2 as id, 
                'Solución de primer nivel' as name, (SELECT count(i.id)   FROM 
                 df_issue_base i inner join df_issue_base_service_order so on i.id=so.issue_base_id 
                 inner join df_issue_service_order_base so_base on so.issue_service_order_id = so_base.id                 
                 where so_base.name='Respuesta dada por la Base de Conocimiento') 
                 as quantity                    
                union
                select 1 as id, 'Solución escalada' as name,
                  (SELECT count(so.id)
                  FROM df_issue_service_order_base so_base inner join df_issue_base_service_order so 
                  on so.issue_service_order_id = so_base.id
                  where 
                  so_base.so_result='solved' and 
                  so_base.name<>'Respuesta dada por la Base de Conocimiento') 
                  as quantity                        
       )""")

df_issue_base_first_line_solution_percent_report()
