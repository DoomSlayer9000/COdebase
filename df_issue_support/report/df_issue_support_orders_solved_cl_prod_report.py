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
class df_issue_support_orders_solved_cl_prod_report(osv.osv):

    _name = 'df.issue.support.orders.solved.cl.prod.report'
    _description = 'Orders Solved Client Product'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Id', readonly=True),
            'partner':fields.char('Client', size=255, readonly=True),
            'product':fields.char('Product', size=255, readonly=True),
            'order_quantity':fields.integer('Orders Quantity', readonly=True),
            'solved_quantity':fields.integer('Orders Solved Quantity', readonly=True),           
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
            create or replace view df_issue_support_orders_solved_cl_prod_report as (                
                SELECT CAST(SUBSTRING(CAST(res_partner.id AS VARCHAR), 5)||SUBSTRING(CAST(issue.product_id AS VARCHAR), 5) AS INT) AS id,
                res_partner.name AS partner,
                product_product.name_template AS product, 
                    count(so.id) AS order_quantity,
                sum(CASE WHEN (so_base.so_result = 'solved') THEN 1 END) AS solved_quantity
                                                      
                FROM df_issue_support issue
                      INNER JOIN df_issue i ON issue.issue_support_id = i.id
                      INNER JOIN res_partner ON issue.partner_support_id = res_partner.id
                      INNER JOIN product_product ON issue.product_id= product_product.id
                      INNER JOIN df_issue_support_service_order so ON issue.id = so.issue_support_id 
                    INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                WHERE so_base.so_result = 'solved' """ + section_const + company_const + ini_date_const + end_date_const +       
                """GROUP BY  res_partner.id,issue.product_id, product_product.name_template, res_partner.name                          
       )""")
    
    def init(self, cr):
        cr.execute("""
            create or replace view df_issue_support_orders_solved_cl_prod_report as (                
                SELECT CAST(SUBSTRING(CAST(res_partner.id AS VARCHAR), 5)||SUBSTRING(CAST(df_issue_support.product_id AS VARCHAR), 5) AS INT) AS id,
                res_partner.name AS partner,
                product_product.name_template AS product, 
                    count(so.id) AS order_quantity,
                sum(CASE WHEN (so_base.so_result = 'solved') THEN 1 END) AS solved_quantity
                                                      
                FROM df_issue_support 
                      INNER JOIN res_partner ON df_issue_support.partner_support_id = res_partner.id
                      INNER JOIN product_product ON df_issue_support.product_id= product_product.id
                      INNER JOIN df_issue_support_service_order so ON df_issue_support.id = so.issue_support_id 
                    INNER JOIN df_issue_service_order_base so_base ON so.issue_service_order_id = so_base.id
                GROUP BY  res_partner.id,df_issue_support.product_id, product_product.name_template, res_partner.name
       )""")

df_issue_support_orders_solved_cl_prod_report()
