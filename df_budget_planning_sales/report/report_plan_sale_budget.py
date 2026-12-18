# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

#
# Please note that these reports are not multi-currency !!!
#

from osv import fields,osv
import tools


class report_plan_sale_budget(osv.osv):
    _name = "report.plan.sale.budget"
    _description = "Operational Plan Sales - Budget"
    _auto = False
    _columns = {
        'partner':fields.many2one('res.partner', 'Supplier', readonly=True),
        'amount': fields.float('amount', readonly=True),
        'type': fields.text('type', readonly=True),
        'product':fields.many2one('product.product', 'Product', readonly=True),
        'cant_product': fields.float('cant_product', readonly=True),
        'price_unit': fields.float('price_unit', readonly=True),
        'proyected': fields.float('proyected', readonly=True),
        'invoiced': fields.float('invoiced', readonly=True),
        'date': fields.date('Order Date', readonly=True, help="Date on which this document has been created"),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True),
        'categ': fields.many2one('product.category','Category of Product', readonly=True),
        'number': fields.text('purchase/invoice', readonly=True),
        'analytic': fields.many2one('account.analytic.account','Analytic Accountt', readonly=True), 
        'per': fields.text('per', readonly=True)            
    }
  
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'report_plan_sale_budget')
        cr.execute("""
            create or replace view report_plan_sale_budget as (
                 Select row_number() over() as id , nro_pur, nro_inv, partner, state, type, analytic, product, cant_product, proyected, invoiced, date, month, categ, number, per
                from ((SELECT p.id as nro_pur , null as nro_inv, p.partner_id as partner, p.state, 's' as type, p.project_id as analytic, l.product_id as product, l.product_uos_qty as cant_product, (l.price_unit*l.product_uos_qty)::decimal(16,2) as proyected, null as invoiced, p.date_order as date, to_char(p.date_order, 'MM') as month, pt.categ_id as categ, p.name as number, to_char(p.date_order, 'YYYY-MM') as per
                    FROM sale_order as p 
                        left join sale_order_line l on (p.id = l.order_id)
            left join product_template pt on (pt.id = l.product_id)    
                        where p.state = 'manual' or p.state = 'progress')
                union all
                (SELECT null as nro_pur, i.id as nro_inv , i.partner_id, i.state, 'f', null as analytic, il.product_id, il.quantity, null as proyected , (il.price_unit * il.quantity)::decimal(16,2) as price_total, i.date_invoice, to_char(i.date_invoice, 'MM') as month, pt.categ_id, i.number as number, to_char(i.date_invoice, 'YYYY-MM') as per  
                    FROM account_invoice as i 
                        left join account_invoice_line il on (i.id = il.invoice_id)
            left join product_template pt on (pt.id = il.product_id)
            where i.type = 'out_invoice' and (i.state = 'open' or i.state = 'paid'))) lista                    
            )
        """)
        
    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):         
        
         
         res = super(report_plan_sale_budget, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
         
         for x in res:
             if 'per' in x.keys() :
                 
                 filters_domain = domain[:]
                 
                 for filter in filters_domain:
                      if filter[0] == 'partner':  
                        partner = filter[2]
                      if filter[0] == 'product':  
                        product = filter[2]  
                 
                 product_obj = self.pool.get('product.product')
                 product_my = product_obj.read(cr, uid, product)
                 
                 if product_my['income_indicator_id'] != 0:
                     indicator = product_my['income_indicator_id'][0]
                     ind_obj = self.pool.get('df.indicator')
                     ind = ind_obj.browse(cr, uid, indicator).description
                     #==========================================================
                     # product_obj = self.pool.get('product.product')
                     # product_my = product_obj.read(cr, uid, product)
                     #==========================================================
                 else:
                     indicator = 0 
                     
                 year = x['per'][:4]
                 if x['per'][5:7] == '01':
                     month_my = 'Enero'
                 elif x['per'][5:7] == '02':
                     month_my = 'Febrero'
                 elif x['per'][5:7] == '03':
                     month_my = 'Marzo'
                 elif x['per'][5:7] == '04':
                     month_my = 'Abril'
                 elif x['per'][5:7] == '05':
                     month_my = 'Mayo'
                 elif x['per'][5:7] == '06':
                     month_my = 'Junio'
                 elif x['per'][5:7] == '07':
                     month_my = 'Julio'
                 elif x['per'][5:7] == '08':
                     month_my = 'Agosto'
                 elif x['per'][5:7] == '09':
                     month_my = 'Septiembre'
                 elif x['per'][5:7] == '10':
                     month_my = 'Octubre'
                 elif x['per'][5:7] == '11':
                     month_my = 'Noviembre'
                 elif x['per'][5:7] == '12':
                     month_my = 'Diciembre'  
                 
                 my_plan = ''
                 plan_obj = self.pool.get('df.budget.plan')
                 plans = plan_obj.search(cr,uid,[('partner_id', '=', partner),('year', '=', year)])
                 
                 for plan in plans:
                      plan_ind_obj = self.pool.get('df.budget.plan.indicator')
                      plan_ind = plan_ind_obj.search(cr,uid,[('plan_id', '=', plan),('indicator_id', '=', indicator)])
                                           
                      if plan_ind != []:
                          for pl in plan_ind:                              
                              plan_ind_ok = plan_ind_obj.browse(cr, uid, pl) 
                              if x['per'][5:7] == '01':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_ind_ok.january)
                              elif x['per'][5:7] == '02':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_ind_ok.february)
                              elif x['per'][5:7] == '03':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_ind_ok.march)
                              elif x['per'][5:7] == '04':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_ind_ok.april)
                              elif x['per'][5:7] == '05':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_ind_ok.may)
                              elif x['per'][5:7] == '06':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_ind_ok.june)
                              elif x['per'][5:7] == '07':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_ind_ok.july)
                              elif x['per'][5:7] == '08':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_id_ok.august)
                              elif x['per'][5:7] == '09':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_id_ok.september)
                              elif x['per'][5:7] == '10':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_id_ok.october)
                              elif x['per'][5:7] == '11':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_id_ok.november)
                              elif x['per'][5:7] == '12':
                                  my_plan = 'Indicador:' + '  ' + ind + '.    ' + 'Plan:' + '  ' + str(plan_id_ok.december)                 
                             
                 x['per'] = month_my + '   ' + 'de' + '  ' + year + '.    ' + my_plan    
         
         return res
          
report_plan_sale_budget()