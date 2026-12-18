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

from osv import fields, osv
from tools.translate import _
import base64

class df_versat_import_account_analytics(osv.osv_memory):
    """ Versat Import"""

    _name = "df.versat.import.account.analytics"
    _description = "Versat Import"
    _columns = {
        'cost_center_file': fields.binary('Cost center', 
                                     filename="module_filename",
                                     required=True, help="Centros.cla",
                                     filters='*.cla'),
        'company_id': fields.many2one('res.company', 'Company',select=1),
		
    }
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.versat.import.account.analytics', context=c),     
    }
    
    def check_import(self,cr, uid, ids,context):
        
        #objetos necesarios para el parseador
        obj = self.browse(cr, uid, ids[0])
        account_analytic_account_obj = self.pool.get('account.analytic.account')
        
        cost_center_file = obj.cost_center_file
        
        str_file = base64.decodestring(cost_center_file)
        
        #construyendo arreglo desde el fichero
        array = str_file.split('\r\n')
        
        #variables
        code = ''
        name = ''
        parent = ''
        type = 'view'
        l_nom_padre = []
        
        #cuenta analitica raiz
        dicc_account_account_analytics = {}
        dicc_account_account_analytics['code'] = "00"
        dicc_account_account_analytics['name'] = "Centros de costo("+str(obj.company_id.name)+")"
        dicc_account_account_analytics['type'] = type
        if parent != '':
            ids = account_analytic_account_obj.search(cr, uid, [('code', '=', parent)])
            account_analytic_account = account_analytic_account_obj.browse(cr, uid, ids[0])
            dicc_account_account_analytics['parent_id'] = account_analytic_account.id
        dicc_account_account_analytics['company_id'] = obj.company_id.id
        account_analytic_account_obj.create(cr, uid, dicc_account_account_analytics, context)
        
        #ciclo de procesamiento
        parent_center = []
        for s in range(len(array)):
            list = array[s].split('=')
            if list[0] == 'Centro':
                parent_center.append(list[1])
                   
        
        
        centro = ''
        nivel = ''
        for s in range(len(array)):
            
            if array[s].find('=') != -1:
                list = array[s].split('=')
                if list[0] == 'Nivel':
                    nivel = list[1].split()
                if list[0] == 'Centro':
                    centro = list[1].split()
                
            if array[s].find('|') != -1:
                list_centro = array[s].split('|')
                if list_centro[2] != 'Inactiva':
                    
                    #para el codigo de los centros
                    code_centro = list_centro[0].split()
                    if nivel[0] == '1':
                        code = code_centro[0]
                    else:
                        code = code_centro[0]
                    
                    #para el nombre de las cuentas
                    name = list_centro[1]
                        
                    #para el parent
                    if nivel[0] == '1':
                        parent = '00'
                    else:
                        parent = centro[0].split()    
                    
                    if parent_center.count(str(code_centro[0])) == 0:
                        type = 'normal' 
                        
                    dicc_account_account_analytics = {}
                    dicc_account_account_analytics['code'] = code
                    dicc_account_account_analytics['name'] = name
                    dicc_account_account_analytics['type'] = type
                    if parent != '':
                        ids = account_analytic_account_obj.search(cr, uid, [('code', '=', parent)])
                        account_analytic_account = account_analytic_account_obj.browse(cr, uid, ids[0])
                        dicc_account_account_analytics['parent_id'] = account_analytic_account.id
                    dicc_account_account_analytics['company_id'] = obj.company_id.id
                    account_analytic_account_obj.create(cr, uid, dicc_account_account_analytics, context)
                        


                                
        value = {
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.versat.import.indicator.element',
            'views': [],
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': {}
            }
        return value
        
df_versat_import_account_analytics()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
