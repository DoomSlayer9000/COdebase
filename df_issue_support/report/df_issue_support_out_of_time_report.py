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
class df_issue_support_out_of_time_report(osv.osv):

    _name = 'df.issue.support.out.of.time.report'
    _description = 'Out of Time Report'
    _auto = False
        
    _columns = { 
            'id':fields.integer('Id', readonly=True),
            'name':fields.char('Ref', size=128, readonly=True),
            'partner':fields.char('Client', size=255, readonly=True),
            'product':fields.char('Product', size=255, readonly=True),
            'time':fields.integer('Time in Hours',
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
            ini_date_const = " AND i.solution_date > to_timestamp('"+ str(context['initial_date']+" 00:00:00")+"','YYYY-MM-DD HH24:MI:SS.ms')"
        if context['end_date']:
            end_date_const = " AND i.solution_date < to_timestamp('"+ str(context['end_date']+ " 24:00:00") +"','YYYY-MM-DD HH24:MI:SS.ms')"
        cr.execute("""
          create or replace view 
            df_issue_support_out_of_time_report as (                
               select df_issue_support.id as id, 
                CAST(i.ref AS VARCHAR) as name,
                 res_partner.name AS partner,
                 product_product.name_template AS product,
                 i.solution_time as time
                 FROM df_issue i
                  inner join df_issue_support on df_issue_support.issue_support_id = i.id                  
                  inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
                  inner join product_product on df_issue_support.product_id= product_product.id
                  inner join df_contract on df_issue_support.contract_id = df_contract.id
                  inner join df_contract_detail_line on df_contract_detail_line.line_id = df_contract.id
                  WHERE i.state='done' and i.solution_time > df_contract_detail_line.max_response_time""" + section_const + company_const + ini_date_const + end_date_const +              
                 """ group by product_product.name_template, i.solution_time, df_issue_support.id, res_partner.name, i.ref
                 order by product_product.name_template                        
       )""")
    
    def init(self, cr):
        cr.execute("""
         create or replace view 
            df_issue_support_out_of_time_report as (                
               select df_issue_support.id as id, 
                 CAST(i.ref AS VARCHAR) as name,
                 res_partner.name AS partner,
                 product_product.name_template AS product,
                 i.solution_time as time
                 FROM df_issue i
                  inner join df_issue_support on df_issue_support.issue_support_id = i.id                  
                  inner join res_partner on df_issue_support.partner_support_id=  res_partner.id
                  inner join product_product on df_issue_support.product_id= product_product.id
                  inner join df_contract on df_issue_support.contract_id = df_contract.id 
                  inner join df_contract_detail_line on df_contract_detail_line.line_id = df_contract.id
                  WHERE i.state='done' and i.solution_time > df_contract_detail_line.max_response_time
                  group by product_product.name_template, i.solution_time, df_issue_support.id, res_partner.name, i.ref 
                  order by product_product.name_template                    
       )""")

df_issue_support_out_of_time_report()
