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

class df_versat_import_indicator_element(osv.osv_memory):
    """ Versat Import"""

    _name = "df.versat.import.indicator.element"
    _description = "Versat Import"
    _columns = {
        'element_file': fields.binary('Element', 
                                     filename="module_filename",
                                     required=True, help="Elementos.cla",
                                     filters='*.cla'),
        'company_id': fields.many2one('res.company', 'Company',select=1),
		
    }
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.versat.import.account.analytics', context=c),     
    }
    
    def check_import(self,cr, uid, ids,context):
        
        #objetos necesarios para el parseador
        obj = self.browse(cr, uid, ids[0])
        indicator_obj = self.pool.get('df.indicator')
        
        element_file = obj.element_file
        
        str_file = base64.decodestring(element_file)
        
        #construyendo arreglo desde el fichero
        array = str_file.split('\r\n')
        
       #variables
        code = ''
        name = ''
        parent = ''
        type = 'view'
        l_nom_padre = []

        #Elemento del gasto raiz
        dicc_indicator = {}
        dicc_indicator['type'] = type
        dicc_indicator['parent_id'] = ''
        dicc_indicator['code'] = "00"
        dicc_indicator['name'] = "Elemento("+str(obj.company_id.name)+")"
        dicc_indicator['company_id'] = obj.company_id.id
        dicc_indicator['outcome'] = True
        indicator_obj.create(cr, uid, dicc_indicator, context)

        #ciclo de procesamiento
        parent_indicator = []
        ban_element = False
        for s in range(len(array)):
            list = array[s].split('|')
            if list[0] == '[Elementos]':
                ban_element = True
            if ban_element != True:
                parent_indicator.append(list[0])



        ban = False
        element = False
        for s in range(len(array)):

            if array[s] == '  (':
                ban = True
            if array[s] == '[Elementos]':
                element = True
            if array[s] == '  )':
                ban = False


            if element == True and ban == False:
                if array[s].find('|') != -1:
                    list_ind = array[s].split('|')

                    #para los datos necesarios
                    code = int(list_ind[0])
                    name = list_ind[1]
                    if list_ind[0] in parent_indicator:
                        type = 'view'
                    else:
                        type = 'normal'

                    dicc_indicator = {}
                    dicc_indicator['code'] = code
                    dicc_indicator['name'] = name
                    dicc_indicator['type'] = type
                    ids = indicator_obj.search(cr, uid, [('code', '=', '00')])
                    indicators = indicator_obj.browse(cr, uid, ids[0])
                    dicc_indicator['parent_id'] = indicators.id
                    dicc_indicator['company_id'] = obj.company_id.id
                    dicc_indicator['outcome'] = True
                    indicator_obj.create(cr, uid, dicc_indicator, context)
            elif element == True and ban == True:
                if array[s].find('|') != -1:
                    list_ind = array[s].split('|')

                    #para los datos necesarios
                    code = int(list_ind[0])
                    name = list_ind[1]
                    parent = int(list_ind[2])
                    type = 'normal'

                    dicc_indicator = {}
                    dicc_indicator['code'] = code
                    dicc_indicator['name'] = name
                    dicc_indicator['type'] = type
                    ids = indicator_obj.search(cr, uid, [('code', '=', parent)])
                    indicators = indicator_obj.browse(cr, uid, ids[0])
                    dicc_indicator['parent_id'] = indicators.id
                    dicc_indicator['company_id'] = obj.company_id.id
                    dicc_indicator['outcome'] = True
                    indicator_obj.create(cr, uid, dicc_indicator, context)

        value = {
            'type': 'ir.actions.act_window_close',
            }
        return value
        
df_versat_import_indicator_element()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
