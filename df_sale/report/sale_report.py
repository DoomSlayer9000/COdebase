##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>).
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

import time
from report import report_sxw


class sale_report( report_sxw.rml_parse ):
    __datas = {}    
    
#    def __init__( self, cr, uid, name, context=None ):
#        super( sale_report, self ).__init__( cr, uid, name, context )
#        self.localcontext.update( {
#            'time': time.strftime('%d %m %Y %H:%M:%S'),
#            'cont': 0,
#            'get_general': self._get_general,
#            'show': self._get_date,
#            'state_show':self._get_colum_state,
#            'company_n':self._company_name,
#        })
    
    def __init__( self, cr, uid, name, context=None ):
            super( sale_report, self ).__init__( cr, uid, name, context )
            user_pool = self.pool.get('res.users')
            user = user_pool.browse(cr,uid, uid, context=context)
            lang = user.context_lang
            self.localcontext.update( {
                'time': time.strftime('%d %m %Y %H:%M:%S'),
                'cont': 0,
                'get_general': self._get_general,
                'show': self._get_date,
                'state_show':self._get_colum_state,
                'company_n':self._company_name,
                'lang':lang
            })
        
    def set_context(self, objects, data, ids, report_type=None):
        self.__datas = data
        return super(sale_report, self).set_context(objects, data, ids, report_type=report_type)
    
    def _get_date(self):
        p_date_fr = self.__datas['date_from']
        p_date_t = self.__datas['date_to']
        
        show_date= {
                    'date_s':"",
                    } 
        
        show_date['date_s']= p_date_fr + "/" + p_date_t if  p_date_fr else "Periodo no seleccionado"
        
        return show_date
    
    def _get_colum_state(self):
        
        p_state = self.__datas['state']
        
        show_state= {
                    'state_s':"",
                    } 
        
        show_state['state_s']= p_state if  p_state else "Estado no seleccionado"
        
        return show_state
    
    def _company_name(self):
        
        u = self.__datas['uids']
        user = self.pool.get('res.users').browse(self.cr, self.uid, [u])
        company = user[0].company_id
        if company:
            name = company['name']
        else:
            name = None
        
        n= {'nam':"",} 
        n['nam']= name
        
        return n
    
    def _get_general(self):
        general = {} 
        cont= 0  
        pool = self.pool.get('res.partner')
        pools = self.pool.get('sale.order')
#       
        p_partner_selection = self.__datas['partner_selection']
        p_date_from = self.__datas['date_from']
        p_date_to = self.__datas['date_to']
        p_customer_id = self.__datas['customer_id']
        p_filter_date = self.__datas['filter']
        p_state = self.__datas['state']
         
        sales=self._get_sales(p_partner_selection,p_date_from, p_date_to, p_customer_id, p_filter_date, p_state) #this method get all sales table'datas 
        
        for sale_id in sales:
                diccionario_sales = {
                                              'client': "", 
                                              'reference': "",
                                              'date_o':"",                                              
                                              'totalaccount': "",
                                              'invoice': "",
                                              'state': "",
                                             }
                id_client = sale_id[2]
                client_name = pool.browse(self.cr, self.uid, id_client)
                id_sal = sale_id[0]
                order = pools.browse(self.cr, self.uid, id_sal)
                         
                diccionario_sales['client']= client_name.name
                diccionario_sales['reference']= sale_id[5]
                diccionario_sales['totalaccount']= sale_id[4]
                diccionario_sales['date_o']= sale_id[1]
                diccionario_sales['invoice']= order.invoiced_amount

                diccionario_sales['state']= sale_id[3]
                                     
                general [cont]= diccionario_sales
                cont+=1                  
        return general 
   
   
    def _get_sales(self,p_partner_selection,p_date_from, p_date_to, p_customer_id, p_filter_date, p_state):          
        pool = self.pool.get('sale.order')
        
        if p_partner_selection == "customer" and p_filter_date =="filter_no" and p_state ==False:
             sales = self._get_cust(p_customer_id)
        elif p_partner_selection == "customer" and p_filter_date =="filter_no" and (p_state =="manual" or p_state =="progress" or p_state =="done"):
            sales = self._get_cust_st(p_state, p_customer_id)
        elif p_partner_selection == "customer" and p_filter_date =="filter_date" and p_state ==False:
            sales = self._get_cust_date(p_date_from, p_date_to, p_customer_id)
        elif p_partner_selection == "customer" and p_filter_date =="filter_date" and (p_state =="manual" or p_state =="progress" or p_state =="done"):
            sales = self._get_cust_all(p_state, p_date_from, p_date_to, p_customer_id)
            
        
        elif p_partner_selection == "all_customer" and p_filter_date =="filter_no" and p_state == False:
            sales = self._get_all()
        elif p_partner_selection == "all_customer" and p_filter_date =="filter_no" and (p_state =="manual" or p_state =="progress" or p_state =="done"):
            sales = self._get_all_st(p_state)
        elif p_partner_selection == "all_customer" and p_filter_date =="filter_date" and p_state ==False:
            sales = self._get_all_d(p_date_from, p_date_to)
        elif p_partner_selection == "all_customer" and p_filter_date =="filter_date" and (p_state =="manual" or p_state =="progress" or p_state =="done"):
            sales = self._get_all_std(p_date_from, p_date_to, p_state)        
        return sales 
    
    def _get_cust(self, p_customer_id):
        self.cr.execute("""select id, date_order, partner_id, state,amount_total, name from sale_order where partner_id = %s and state in ('done', 'manual', 'progress') order by partner_id""" % (p_customer_id),)
        sales = self.cr.fetchall()
        return sales
    
    def _get_cust_st(self, p_state, p_customer_id):
        self.cr.execute("""select id, date_order, partner_id, state, amount_total, name from sale_order where state = '%s' and partner_id = %s order by partner_id""" % (str(p_state),(p_customer_id),))
        sales = self.cr.fetchall()
        return sales
    
    def _get_cust_date(self, p_date_from, p_date_to, p_customer_id):
        query = "select id, date_order, partner_id, state,amount_total, name from sale_order where state in ('done', 'manual', 'progress') and date_order between '%s' and '%s' and partner_id = %s order by partner_id" % ((p_date_from), (p_date_to), (p_customer_id),)
        self.cr.execute(query)
        sales = self.cr.fetchall()
        return sales
    
    def _get_cust_all(self, p_state, p_date_from, p_date_to, p_customer_id):
        query = "select id, date_order, partner_id, state,amount_total, name from sale_order where state = '%s' and date_order between '%s' and '%s' and partner_id = %s order by partner_id" % (str(p_state),(p_date_from), (p_date_to), (p_customer_id),)
        self.cr.execute(query)
        sales = self.cr.fetchall()
        return sales
    
    def _get_all(self):
        self.cr.execute("""select id, date_order, partner_id, state,amount_total, name from sale_order where state in ('done', 'manual', 'progress') order by partner_id""")
        sales = self.cr.fetchall()
        return sales
    
    def _get_all_st(self, p_state):
        self.cr.execute("""select id, date_order, partner_id, state,amount_total, name from sale_order where state = '%s' order by partner_id""" % (str(p_state),))
        sales = self.cr.fetchall()
        return sales
    
    def _get_all_d(self, p_date_from, p_date_to):
        query = "select id, date_order, partner_id, state,amount_total, name from sale_order where state in ('done', 'manual', 'progress') and date_order between '%s' and '%s' order by partner_id" % ((p_date_from), (p_date_to),)
        self.cr.execute(query)
        sales = self.cr.fetchall()
        return sales
    
    def _get_all_std(self, p_date_from, p_date_to, p_state):
        query = "select id, date_order, partner_id, state,amount_total, name from sale_order where state = '%s' and date_order between '%s' and '%s' order by partner_id" % (str(p_state),(p_date_from), (p_date_to),)
        self.cr.execute(query)
        sales = self.cr.fetchall()
        return sales
    
report_sxw.report_sxw( 'report.df_sale_report', 'sale.order',
                       'df_comercial/df_sale/report/sale_report.rml', parser = sale_report, header=False )