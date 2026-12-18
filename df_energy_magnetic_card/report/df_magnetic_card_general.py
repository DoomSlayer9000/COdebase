# -*- coding: utf-8 -*-
########################################################

from osv import fields, osv
from tools.translate import _
import time
from report import report_sxw
import calendar
import datetime


class df_magnetic_card_general(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_magnetic_card_general, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,           
            'get_data': self.get_data,
            'get_data2': self.get_data2,
#            'get_data3': self.get_data3,
 
        })


    def get_data(self,form):
        data = {}
        year = form['year']
        month = form['month']
        company = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.magnetic.card', context=None),
        id_company = company[0]
        sql = """   select *
                    from (select DISTINCT ON(df_energy_card_general_ledger_view.magnetic_card_id, df_energy_card_general_ledger_view.energy_source_id ) 
                                df_energy_card_general_ledger_view.magnetic_card_id, df_magnetic_card.name, df_energy_card_general_ledger_view.date, 
                                df_energy_card_general_ledger_view.energy_source_id, opening_balance_amount, price, 
                                df_energy_source.name as energy_name, resource_resource.name as responsible,
                                account_analytic_account.name as ccost
                          from df_energy_card_general_ledger_view
                          inner join df_energy_magnetic_card on df_energy_magnetic_card.id = df_energy_card_general_ledger_view.magnetic_card_id
                          inner join df_energy_source on   df_energy_card_general_ledger_view.energy_source_id = df_energy_source.id
                          inner join df_magnetic_card on df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id
                          inner join hr_employee on df_magnetic_card.worker_id = hr_employee.id
                          inner join resource_resource on hr_employee.resource_id = resource_resource.id
                          left join account_analytic_account on hr_employee.ccost_id = account_analytic_account.id
                          Where date_part('year', df_energy_card_general_ledger_view.date) = """ + str(year) +  """ and 
                                date_part('month', df_energy_card_general_ledger_view.date) = """ + str(month) + """
                               AND  df_energy_card_general_ledger_view.company_id = """ + str(id_company) + """
                          order by magnetic_card_id, df_energy_card_general_ledger_view.energy_source_id, date, document_type, document_number
                        )  as princ 
                    order by princ.magnetic_card_id, date"""
        
        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        if len(data) == 0:
           raise osv.except_osv(_('Warning !'), _('No data to display.'))  
         
        return data

    def get_data2(self,form, card_id, energy_id):
        data = {}
        year = form['year']
        month = form['month']
        company = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.magnetic.card', context=None),
        id_company = company[0]
        sql = """   select to_char(date, 'dd/mm/yyyy HH:MI' ) as date, df_energy_card_general_ledger_view.magnetic_card_id, 
                           case when document_type = '1' then 'Carga'
                                when document_type = '2' then 'Traspaso'
                                when document_type = '3' then 'Tickect'
                                when document_type = '4' then 'Ajuste'
                                when document_type = '5' then 'CPort.'
                                when document_type = '6' then 'Transf.'
                                when document_type = '7' then 'CPort.'
                           end as document_type, 
                           document_number, input_units, input_amount::numeric(9,2) as input_amount, opening_balance_units, 
                           opening_balance_amount, output_units, output_amount, ending_balance_units, 
                           ending_balance_amount::numeric(9,2) as ending_balance_amount, df_energy_card_general_ledger_view.energy_source_id
                    from df_energy_card_general_ledger_view
                    inner join df_energy_magnetic_card on df_energy_magnetic_card.magnetic_card_id   = df_energy_card_general_ledger_view.magnetic_card_id
                    inner join df_magnetic_card on df_energy_magnetic_card.magnetic_card_id = df_magnetic_card.id   
                    Where df_energy_card_general_ledger_view.magnetic_card_id =  """ + str(card_id) +  """ 
                           and df_energy_card_general_ledger_view.energy_source_id = """ + str(energy_id)  + """ 
                           and  date_part('year', date) = """  + str(year) +  """ and date_part('month', date) = """ + str(month) + """ 
                           AND  df_energy_card_general_ledger_view.company_id = """ + str(id_company) + """ 
                    order by "name", magnetic_card_id, date, document_type, document_number """ 
                      

        self.cr.execute(sql)
        data = self.cr.dictfetchall()
        return data

 
    
          
 
report_sxw.report_sxw('report.df.magnetic.card.general', 'df.energy.magnetic.card', 'df_energy_magnetic_card/report/df_magnetic_card_general.rml', parser=df_magnetic_card_general, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: