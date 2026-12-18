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

class df_issue_support_avg_solution_time_cl_prod(osv.osv):
    _name = 'df.issue.support.avg.solution.time.cl.prod'
    _description = 'Average Solution Time by Client/Product'
    _auto = False       

    _columns = { 
            'id':fields.integer('Id', readonly=True),
            'product':fields.char('Product', size=255, readonly=True),
            'issue_solved_this_month':fields.integer('Recibidos y resueltos este período', readonly=True),
            'issue_solved_last_months':fields.integer('Resueltos de períodos anteriores', readonly=True),
            'issue_quantity':fields.integer('Total Issues Quantity', readonly=True),
            'sol_time_avg':fields.float('Solution Time Average', readonly=True),
            'solved_quantity':fields.integer('Solved Issues', readonly=True),
            'percent':fields.integer('Percent', readonly=True),      
        }

    def update_data(self, cr, context=None):
        section_const = ""
        company_const = ""
        ini_date_const = ""
        end_date_const = ""

        if context['section_id']:
            section_const = " AND df_issue.section_id = " + str(context['section_id'])
        if context['company_id']:
            company_const = " AND df_issue.company_id = " + str(context['company_id'])
        if context['initial_date']:
            ini_date_const = " AND df_issue.solution_date >= to_timestamp('"+ str(context['initial_date']+" 00:00:00") +"','YYYY-MM-DD HH24:MI:SS.ms')"
            #ini_date_const = ini_date_const+ " 00:00:00"
            
        if context['end_date']:
            end_date_const = " AND df_issue.solution_date <= to_timestamp('"+ str(context['end_date']+ " 24:00:00") +"','YYYY-MM-DD HH24:MI:SS.ms')"
            #end_date_const = end_date_const + " 24:00:00"
        if context['initial_date']:
            ini_date = " AND df_issue.date >= to_timestamp('"+ str(context['initial_date']+" 00:00:00")+"','YYYY-MM-DD HH24:MI:SS.ms')"
        if context['end_date']:
            end_date = " AND df_issue.date <= to_timestamp('"+ str(context['end_date']+ " 24:00:00") +"','YYYY-MM-DD HH24:MI:SS.ms')"
        if context['initial_date']:
            date = " AND df_issue.date < to_timestamp('"+ str(context['initial_date']+" 00:00:00")+"','YYYY-MM-DD HH24:MI:SS.ms')"    
        cr.execute("""
            create or replace view df_issue_support_avg_solution_time_cl_prod as (
     SELECT supp.product_id as id,
       product_product.name_template as product, 
       count(product_product.id) as issue_quantity,
       (SELECT count(df_issue_support.product_id)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id
           """+ section_const + company_const + ini_date_const + end_date_const + ini_date + end_date +             
                """)             
                 as issue_solved_this_month,
       (SELECT count(df_issue_support.product_id)
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id
           """+ section_const + company_const + ini_date_const + end_date_const + date +             
                """)             
                 as issue_solved_last_months,          
                 
       (SELECT count(df_issue_support.product_id)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id"""+ section_const + company_const + ini_date_const + end_date_const +              
                """) as solved_quantity,
       round(
(SELECT count(df_issue_support.product_id)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id"""+ section_const + company_const  + ini_date_const + end_date_const +              
                """)*100.0/count(product_product.id)
        ,2)
       as percent,
       (SELECT avg(df_issue.solution_time)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id"""+ section_const + company_const  + ini_date_const + end_date_const +              
                """) as sol_time_avg
       FROM df_issue_support supp
            inner join df_issue on supp.issue_support_id = df_issue.id
               inner join res_partner on supp.partner_support_id=  res_partner.id
               inner join product_product on supp.product_id= product_product.id
       WHERE  true""" + section_const + company_const  + ini_date + end_date +  
                """       
       GROUP BY supp.product_id, product_product.name_template     
       )""")    

    def init(self, cr):
        cr.execute("""
            create or replace view df_issue_support_avg_solution_time_cl_prod as ( 
                SELECT supp.product_id as id,                
       product_product.name_template as product, 
       count(product_product.id) as issue_quantity,
       (SELECT count(df_issue_support.product_id)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id) as issue_solved_this_month,
       (SELECT count(df_issue_support.product_id)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id) as issue_solved_last_months,        
       (SELECT count(df_issue_support.product_id)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id) as solved_quantity,
       round((SELECT count(df_issue_support.product_id)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id)*100/count(product_product.id)
       , 2)
       as percent,
       (SELECT avg(df_issue.solution_time)  
       FROM df_issue
               inner join df_issue_support on df_issue_support.issue_support_id = df_issue.id 
               inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
               inner join product_product on df_issue_support.product_id= product_product.id
       WHERE df_issue.state='done' AND df_issue_support.product_id=supp.product_id)       
        as sol_time_avg
       FROM df_issue_support supp
            inner join df_issue on supp.issue_support_id = df_issue.id
               inner join res_partner on supp.partner_support_id=  res_partner.id
               inner join product_product on supp.product_id= product_product.id              
       GROUP BY supp.product_id, product_product.name_template  
       )""")
df_issue_support_avg_solution_time_cl_prod()