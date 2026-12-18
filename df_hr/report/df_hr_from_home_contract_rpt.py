# -*- encoding: utf-8 -*-
'''
Created on 1/07/2013
@author: fidel
@organization: Desoft Hlg
 
'''
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>). All Rights Reserved
#    $Id$
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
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
from datetime import timedelta
from datetime import date,datetime
from report import report_sxw
import addons

class df_hr_from_home_contract_rpt(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_hr_from_home_contract_rpt, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({'time': time,
                                   'cr':cr,
                                   'uid':uid,
                                   'get_address':self.get_address,
                                   'get_company_address':self.get_company_address,
                                   'get_duration':self.get_duration
                                   })
        
    def get_address(self,cr, uid,adderss_id):                
        dire=self.pool.get('res.partner.address')._display_address(cr, uid, adderss_id)
        return dire
            
    def get_company_address(self,cr, uid,company): 
        if company:
            dire='Calle '+company.street+' entre '+company.street2+' y '+company.street3 +', '+company.city+' CP: '+company.zip
        return dire
        
    def get_duration(self,cr, uid, start_date, end_date):
        start_date= datetime.strptime(start_date, '%Y-%m-%d')
        end_date= datetime.strptime(end_date, '%Y-%m-%d')
        lapso=end_date-start_date
        cant=lapso.days
        return cant
    
dir =addons.get_module_path("df_hr")+'/report/df_hr_from_home_contract.rml'

report_sxw.report_sxw('report.fromhome.contract',      #nombre del reporte
                      'hr.contract',                    #model de la cual se toman los datos del reporte 
                      dir,                              #direccion del reporte .rml
                      parser=df_hr_from_home_contract_rpt) #