# -*- encoding: utf-8 -*-
'''
Created on 20/06/2013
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
from df_hr_approved_jobs import _get_company_address

class df_hr_temporary_contract_rpt(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_hr_temporary_contract_rpt, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({'time': time,
                                   'cr':cr,
                                   'uid':uid,
                                   'get_address':self.get_address,
                                   'get_company_address':self.get_company_address,
                                   'get_duration':self.get_duration,
                                   'get_function_list':self.get_function_list
                                   })

    def get_address(self, cr, uid, address_id):
        address = False
        concat_address = []
        if address_id:
            obj = self.pool.get('res.partner.address').browse(cr, uid, address_id.id)
            if obj.street: concat_address.append('Calle' + ' ' + obj.street)
            if obj.number: concat_address.append('No.' + ' ' + obj.number)
            street3 = obj.street3 and (' ' + 'y' + ' ' + obj.street3) or ''
            if obj.street2: concat_address.append('e/' + ' ' + obj.street2 + street3)
            if obj.city: concat_address.append(obj.city)
            if obj.municipality_id: concat_address.append(obj.municipality_id.name)
            if obj.state_id: concat_address.append(obj.state_id.name)
            if obj.country_id: concat_address.append(obj.country_id.name)
            if concat_address: address = ", ".join(concat_address)
        return address

    def get_company_address(self, cr, uid, company):
        return _get_company_address(company)

    def get_duration(self,cr, uid, start_date, end_date):
        start_date= datetime.strptime(start_date, '%Y-%m-%d')
        end_date= datetime.strptime(end_date, '%Y-%m-%d')
        lapso=end_date-start_date
        cant=lapso.days
        return cant

    def get_function_list(self,cr, uid, lista_funct):
        str_list=""
        for fun in lista_funct:
            str_list += " - "+fun.name+"\n"

        if str_list == "":
            str_list="""_________________________________________
                        _________________________________________
                        _________________________________________ """

        return str_list

report_sxw.report_sxw('report.contract.temporary',      #nombre del reporte
                      'hr.contract',                    #model de la cual se toman los datos del reporte
                      'addons/df_hr/report/df_hr_temporary_contract.rml',                              #direccion del reporte .rml
                      parser=df_hr_temporary_contract_rpt) #
