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
class df_issue_base_orders_solved_report(osv.osv):

    _name = 'df.issue.base.orders.solved.report'
    _description = 'Orders Solved'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Id', readonly=True), 
            'name':fields.char('Name', size=255, readonly=True),          
            'quantity':fields.integer('Number of orders solved', readonly=True),          
                        
        }
    
    def init(self, cr):
        cr.execute("""
            create or replace view df_issue_base_orders_solved_report as (                
                select 2 as id, 
                'Resueltas' as name, (SELECT count(so_base.id)
                  FROM df_issue_service_order_base so_base 
                  inner join df_issue_base_service_order so on so.issue_service_order_id = so_base.id 
                  where so_base.so_result='solved') as quantity                    
                union
                select 1 as id, 'No Resueltas' as name,
                  (SELECT count(so_base.id)
                  FROM df_issue_service_order_base so_base
                  inner join df_issue_base_service_order so on so.issue_service_order_id = so_base.id
                  where so_base.so_result='unsolved') as quantity                         
       )""")

df_issue_base_orders_solved_report()
