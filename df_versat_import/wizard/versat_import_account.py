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
from xml.dom import minidom



class df_versat_import(osv.osv_memory):
    """ Versat Import"""

    _name = "df.versat.import"
    _description = "Versat Import"
    _columns = {
        'account_file': fields.binary('Account file',
                                     filename="module_filename",
                                     required=True, help="Cuentas.cla",
                                     filters='*.cla'),
        'level_1':fields.integer("Level 1", required=True),
        'level_2':fields.integer("Level 2", required=True),
        'level_3':fields.integer("Level 3", required=True),
        'level_4':fields.integer("Level 4", required=True),
        'level_5':fields.integer("Level 5", required=True),
		'company_id': fields.many2one('res.company', 'Company',select=1),

    }
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.versat.import', context=c),     
    }
    
    def check_import(self,cr, uid, ids,context):
        
        #limpiando las tablas
        sql='delete from account_account where true'
        cr.execute(sql)
        sql='delete from account_account_template where true'
        cr.execute(sql)
        sql='delete from account_account_type where true'
        cr.execute(sql)
        sql='delete from account_chart_template where true'
        cr.execute(sql)
        sql='delete from df_format where true'
        cr.execute(sql)
        sql='delete from df_format_line where true'
        cr.execute(sql)
        sql='delete from df_indicator where true'
        cr.execute(sql)

        #objetos necesarios para el parseador
        obj = self.browse(cr, uid, ids[0])
        account_type_obj = self.pool.get('account.account.type')
        format_line_obj = self.pool.get('df.format.line')
        format_obj = self.pool.get('df.format')
        company_obj = self.pool.get('res.company')
        user_obj = self.pool.get('res.users')
        account_chart_template_obj = self.pool.get('account.chart.template')
        account_account_obj = self.pool.get('account.account')
        
        
        #generando lineas de formato
        #Nivel 1
        format_line_id = ''
        dicc_format_line = {}
        dicc_format_line['name'] = 'Level 1'
        dicc_format_line['code'] = '01'
        dicc_format_line['length_level'] = obj.level_1
        dicc_format_line['type'] = 'view'
        dicc_format_line['level'] = '1'
        dicc_format_line['parent_id'] = format_line_id
        format_line_id = format_line_obj.create(cr, uid, dicc_format_line, context)

        #Nivel 2
        dicc_format_line = {}
        dicc_format_line['name'] = 'Level 2'
        dicc_format_line['code'] = '02'
        dicc_format_line['length_level'] = obj.level_2
        dicc_format_line['type'] = 'view'
        dicc_format_line['level'] = '2'
        dicc_format_line['parent_id'] = format_line_id
        format_line_id = format_line_obj.create(cr, uid, dicc_format_line, context)

        #Nivel 3
        dicc_format_line = {}
        dicc_format_line['name'] = 'Level 3'
        dicc_format_line['code'] = '03'
        dicc_format_line['length_level'] = obj.level_3
        dicc_format_line['type'] = 'view'
        dicc_format_line['level'] = '3'
        dicc_format_line['parent_id'] = format_line_id
        format_line_id = format_line_obj.create(cr, uid, dicc_format_line, context)

        #Nivel 4
        dicc_format_line = {}
        dicc_format_line['name'] = 'Level 4'
        dicc_format_line['code'] = '04'
        dicc_format_line['length_level'] = obj.level_4
        dicc_format_line['type'] = 'view'
        dicc_format_line['level'] = '4'
        dicc_format_line['parent_id'] = format_line_id
        format_line_id = format_line_obj.create(cr, uid, dicc_format_line, context)

        #Nivel 5
        dicc_format_line = {}
        dicc_format_line['name'] = 'Level 5'
        dicc_format_line['code'] = '05'
        dicc_format_line['length_level'] = obj.level_5
        dicc_format_line['type'] = 'view'
        dicc_format_line['level'] = '5'
        dicc_format_line['parent_id'] = format_line_id
        format_line_id = format_line_obj.create(cr, uid, dicc_format_line, context)


        #generando formato
        dicc_format = {}
        dicc_format['name'] = "Formato completo"
        dicc_format['code'] = "01"
        dicc_format['state'] = "complete"
        dicc_format['separator'] = "-"
        ids = format_line_obj.search(cr, uid, [('code', '=', '01')])
        format_line = format_line_obj.browse(cr, uid, ids[0])
        dicc_format['format_lines_id'] = format_line.id
        dicc_format['active'] = "True"
        dicc_format['company_id'] = obj.company_id.id
        format_id = format_obj.create(cr, uid, dicc_format, context)
        
        account_file = obj.account_file

        str_file = base64.decodestring(account_file)

        #construyendo arreglo desde el fichero
        array = str_file.split('\r\n')

        #listas
        padres = []
        l_nom_padre = []

        #cargando tipos de cuentas
        dicc_account_type = {'ACTIVOS/Vista':'actv',
        'ACTIVOS CIRCULANTES':'actc',
        'ACTIVO A LARGO PLAZO':'actlp',
        'ACTIVOS FIJOS':'actf',
        'ACTIVOS DIFERIDOS':'actd',
        'OTROS ACTIVOS':'actoa',
        'CUENTAS REGULADORAS DE ACTIVOS':'actcra',
        'PASIVOS/Vista':'pasvv',
        'PASIVOS CIRCULANTES':'pasvc',
        'PASIVOS A LARGO PLAZO':'pasvalp',
        'PASIVOS DIFERIDOS':'pasvd',
        'OTROS PASIVOS':'pasvop',
        'PATRIMONIO/Vista':'patv',
        'PATRIMONIO NETO':'patn',
        'PATRIMONIO NETO/Vista':'patn',
        'GASTOS DE PRODUCCION/Vista':'gastpv',
        'CUENTAS NOMINALES/Vista':'ctanv',
        'CUENTAS NOMINALES DEUDORAS':'ctand',
        'CUENTAS NOMINALES ACREEDORAS':'ctana',
        'CUENTA DE CIERRE/Vista':'ctacv',
        'CAPITAL CONTABLE/Vista':'patccv',
        'Raiz/Vista': 'view',
        'MEMO': 'memo'}

        list_account_type = ['ACTIVOS/Vista',
        'ACTIVOS CIRCULANTES',
        'ACTIVO A LARGO PLAZO',
        'ACTIVOS FIJOS',
        'ACTIVOS DIFERIDOS',
        'OTROS ACTIVOS',
        'CUENTAS REGULADORAS DE ACTIVOS',
        'PASIVOS/Vista',
        'PASIVOS CIRCULANTES',
        'PASIVOS A LARGO PLAZO',
        'PASIVOS DIFERIDOS',
        'OTROS PASIVOS',
        'PATRIMONIO/Vista',
        'PATRIMONIO NETO',
        'PATRIMONIO NETO/Vista',
        'GASTOS DE PRODUCCION/Vista',
        'CUENTAS NOMINALES/Vista',
        'CUENTAS NOMINALES DEUDORAS',
        'CUENTAS NOMINALES ACREEDORAS',
        'CUENTA DE CIERRE/Vista',
        'CAPITAL CONTABLE/Vista',
        'Raiz/Vista',
        'MEMO']

        for at in list_account_type:
            d = {}
            d['name'] = at
            d['code'] = dicc_account_type[at]

            report_type = 'none'
            close_method = 'none'#cambiar esto cuando tenga la ultima version
            if at=='ACTIVOS/Vista' or at=='ACTIVOS CIRCULANTES' or at=='ACTIVO A LARGO PLAZO' or at=='ACTIVOS FIJOS' or at=='ACTIVOS DIFERIDOS' or at=='OTROS ACTIVOS' or at=='CUENTAS REGULADORAS DE ACTIVOS':
                report_type = 'asset'
            elif at=='PASIVOS/Vista' or at=='PASIVOS CIRCULANTES' or at=='PASIVOS A LARGO PLAZO' or at=='PASIVOS DIFERIDOS' or at=='OTROS PASIVOS':
                report_type = 'liability'
            elif at=='CUENTAS NOMINALES DEUDORAS':
                report_type = 'expense'
                close_method = 'cnominal'
            elif at=='CUENTAS NOMINALES ACREEDORAS':
                report_type = 'income'
                close_method = 'cnominal'
            elif at=='CUENTAS NOMINALES/Vista':
                close_method = 'cnominal'
            elif at=='CUENTA DE CIERRE/Vista' or 'CAPITAL CONTABLE/Vista' or 'Raiz/Vista':
                close_method = 'none'



            d['report_type'] = report_type
            d['close_method'] = close_method
            account_type_obj.create(cr, uid, d, context)
        #fin cargando tipos de cuentas

        #generando formato raiz line
        dicc_format_line_raiz = {}
        dicc_format_line_raiz['name'] = "Formato raiz linea"
        dicc_format_line_raiz['code'] = "00"
        dicc_format_line_raiz['length_level'] = "6"
        dicc_format_line_raiz['type'] = "normal"
        dicc_format_line_raiz['level'] = "0"
        id_format_line_raiz = format_line_obj.create(cr, uid, dicc_format_line_raiz, context)

        #generando formato raiz
        dicc_format = {}
        dicc_format['name'] = "Formato raiz"
        dicc_format['code'] = "00"
        dicc_format['state'] = "complete"
        dicc_format['separator'] = "-"
        dicc_format['format_lines_id'] = id_format_line_raiz
        dicc_format['active'] = "True"
        dicc_format['company_id'] = obj.company_id.id
        format_id = format_obj.create(cr, uid, dicc_format, context)

        #generando chart template
        dicc_chart_template = {}
        dicc_chart_template['name'] = "Exportado desde VERSAT"
        account_chart_template_id = account_chart_template_obj.create(cr, uid, dicc_chart_template, context)

        #generando account.account
        dicc_account_account_template = {}
        dicc_account_account_template['name'] = "Clasificador de cuentas("+str(obj.company_id.name)+")"
        dicc_account_account_template['code'] = "0"
        dicc_account_account_template['reconcile'] = "False"
        dicc_account_account_template['parent_id'] = ""
        dicc_account_account_template['nature'] = "mixed"
        dicc_account_account_template['type'] = "view"
        dicc_account_account_template['chart_template_id'] = account_chart_template_id
        ids = account_type_obj.search(cr, uid, [('name', '=', 'Raiz/Vista')])
        account_type = account_type_obj.browse(cr, uid, ids[0])
        dicc_account_account_template['user_type'] = account_type.id
        dicc_account_account_template['user_code'] = "0"
        dicc_account_account_template['format_id'] = format_id
        dicc_account_account_template['company_id'] = obj.company_id.id
        dicc_account_account_template['code_complete'] = "0"
        account_account_obj.create(cr, uid, dicc_account_account_template, context)

        #primer recorrido saber cuales son las cuentas que son hijas
        arreglo = []
        parent_account = []
        e = {}
        lista = [1,2,3,4,5]
        for i in range(len(array)):
            if array[i].find('=') != -1:
                list = array[i].split('=')
                if list[0] == 'Nivel':
                    l2 = [n + i for n in lista]
                    for g in l2:
                        if g < len(array):
                            new = array[g].split()
                            if len(new) > 0:
                                if new[0] == '[Cuentas]':
                                    linea_cuenta = array[g+1].split('|')
                                    name_cuenta = linea_cuenta[0].split()
                                    lev = list[1].split()
                                    if not e.has_key(lev[0]):
                                        e[lev[0]] = len(name_cuenta[0])
                if list[0] == 'Cuenta':
                    parent_account.append(list[1])


        #generando clasificador de cuentas
        nivel = 0
        cuenta = 0
        analisis = ''
        dir_cuentas = {}
        dir_user_type = {}
        for s in range(len(array)):

            if array[s].find('=') != -1:
                list = array[s].split('=')
                if list[0] == 'Nivel':
                    nivel = list[1].split()
                if list[0] == 'Cuenta':
                    cuenta = list[1]
                if list[0] == 'Analisis':
                    analisis = list[1].split()


            if array[s].find('|') != -1:
                list_cuenta = array[s].split('|')
                if list_cuenta[1] != 'Inactiva':
                    if not(int(list_cuenta[0]) <= 100 and nivel[0] == '1'):
                        name = ''
                        desc = ''
                        nature = ''
                        type = ''
                        parent = ''
                        format = ''
                        type_account = 'view'

                        #para el formato
                        format = '0'+str(nivel[0])
                        ids_format_line = format_line_obj.search(cr, uid, [('code', '=', format)])
                        format_line = format_line_obj.browse(cr, uid, ids_format_line[0])


                        #para el nombre de las cuentas
                        name_cuenta = list_cuenta[0].split()
                        name = name_cuenta[0]

                        if len(name) != format_line.length_level:
                            t = format_line.length_level - len(name)
                            for df in range(t):
                                name += ' '




                        if len(list_cuenta) > 2:
                            #para la descripcion de las cuentas
                            desc = list_cuenta[2]

                            #para naturaleza de la cuenta
                            nature_str = list_cuenta[3].split()
                            if nature_str[0] == 'Deudora':
                                nature = 'debitor'
                            if nature_str[0] == 'Acreedora':
                                nature = 'creditor'

                            if nivel[0] == '1':
                                dir_cuentas[name] = nature
                            else:
                                dir_cuentas[cuenta + name] = nature


                        else:
                            #para la descripcion de las cuentas
                            desc = ''

                            #para naturaleza de la cuenta
                            nature = dir_cuentas[cuenta]

                            dir_cuentas[name] = nature

                        #para el user_type
                        if nivel[0] == '1':
                            name_cuenta_int = int(name_cuenta[0])


                        if nivel[0] == '1':
                            if name_cuenta_int >= 101 and name_cuenta_int <= 211:
                                type = 'ACTIVOS CIRCULANTES'
                            elif name_cuenta_int >= 215 and name_cuenta_int <= 237:
                                type = 'ACTIVO A LARGO PLAZO'
                            elif name_cuenta_int >= 240 and name_cuenta_int <= 291:
                                type = 'ACTIVOS FIJOS'
                            elif name_cuenta_int >= 300 and name_cuenta_int <= 319:
                                type = 'ACTIVOS DIFERIDOS'
                            elif name_cuenta_int >= 330 and name_cuenta_int <= 364:
                                type = 'OTROS ACTIVOS'
                            elif name_cuenta_int >= 365 and name_cuenta_int <= 399:
                                type = 'CUENTAS REGULADORAS DE ACTIVOS'
                            elif name_cuenta_int >= 400 and name_cuenta_int <= 499:
                                type = 'PASIVOS CIRCULANTES'
                            elif name_cuenta_int >= 500 and name_cuenta_int <= 543:
                                type = 'PASIVOS A LARGO PLAZO'
                            elif name_cuenta_int >= 545 and name_cuenta_int <= 549:
                                type = 'PASIVOS DIFERIDOS'
                            elif name_cuenta_int >= 555 and name_cuenta_int <= 590:
                                type = 'OTROS PASIVOS'
                            elif name_cuenta_int >= 600 and name_cuenta_int <= 699:
                                type = 'PATRIMONIO/Vista'
                            elif name_cuenta_int >= 700 and name_cuenta_int <= 739:
                                type = 'GASTOS DE PRODUCCION/Vista'
                            elif name_cuenta_int >= 800 and name_cuenta_int <= 899:
                                type = 'CUENTAS NOMINALES DEUDORAS'
                            elif name_cuenta_int >= 900 and name_cuenta_int <= 998:
                                type = 'CUENTAS NOMINALES ACREEDORAS'
                            elif name_cuenta_int == 999:
                                type = 'CUENTA DE CIERRE/Vista'
                            else:
                                type = 'MEMO'
                            dir_user_type[name] = type
                        else:
                            dir_user_type[cuenta + name] = dir_user_type[cuenta]
                            type = dir_user_type[cuenta]

                        #para el parent_id
                        if nivel[0] != '1':
                            parent = cuenta

                        #para el type
                        if nivel[0] == '1':
                            if parent_account.count(str(name)) == 0:
                                type_account = 'other'
                        else:
                            if parent_account.count(str(cuenta) + str(name)) == 0:
                                type_account = 'other'


                        dicc_account_account = {}

                        dicc_account_account['name'] = desc

                        if nivel[0] == '1':
                            dicc_account_account['code_complete'] = name
                        else:
                            dicc_account_account['code_complete'] = str(cuenta)+str(name)


                        if parent != '':
                            ids = account_account_obj.search(cr, uid, [('code_complete', '=', parent)])
                            account_account = account_account_obj.browse(cr, uid, ids[0])
                            dicc_account_account['parent_id'] = account_account.id
                        else:
                            ids = account_account_obj.search(cr, uid, [('code_complete', '=', '0')])
                            account_account = account_account_obj.browse(cr, uid, ids[0])
                            dicc_account_account['parent_id'] = account_account.id

                        dicc_account_account['user_code'] = name

                        if account_account.code != '0':
                            dicc_account_account['code'] = str(account_account.code) + '-' + name
                        else:
                            dicc_account_account['code'] = name

                        dicc_account_account['reconcile'] = "False"

                        dicc_account_account['nature'] = nature

                        dicc_account_account['type'] = type_account

                        dicc_account_account['chart_template_id'] = account_chart_template_id
                        ids = account_type_obj.search(cr, uid, [('name', '=', type)])
                        account_type = account_type_obj.browse(cr, uid, ids[0])

                        dicc_account_account['user_type'] = account_type.id
                        ids = format_obj.search(cr, uid, [('code', '=', '01')])
                        format_r = format_obj.browse(cr, uid, ids[0])

                        dicc_account_account['format_id'] = format_r.id

                        dicc_account_account['company_id'] = obj.company_id.id


                        account_account_obj.create(cr, uid, dicc_account_account, context)
                        
        value = {
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.versat.import.account.analytics',
            'views': [],
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': {}
            }
        return value 
        
df_versat_import()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
