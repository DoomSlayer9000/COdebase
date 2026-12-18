from osv import fields, osv
from tools.translate import _
import pooler
import time
from datetime import datetime
import tempfile
import os
import StringIO
import base64
import simplejson as json
from xml.dom.minidom import Document


class df_account_siscont_export(osv.osv_memory):
    """

    """
    _name = 'df.account.siscont.export'
    _description = ""

    _columns = {
        'module_file': fields.binary('File', filename="module_filename"),
        'module_filename': fields.char('File name', size=64),
    }

    def _encode(self, cr, uid, ids, context):
        """
        Encodes the plan selected and creates the download file
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: ID of the plan selected
        @param context: A standard dictionary
        @return: A base 64 string ready to be writed in the file
        """
        if context is None:
            context = {}

        account_analytic_account_obj = self.pool.get('account.analytic.account')
        account_account_obj = self.pool.get('account.account')

        user = self.pool.get('res.users').browse(cr, uid, uid)

        account_move = self.pool.get('account.move').browse(cr, uid, context['active_ids'], context=context)

        d = Document()

        raiz = d.createElement('ComproImportados')

        for mov in account_move:

            if mov.state != 'posted':
                raise osv.except_osv(_("Error !"), _("Debe estar posteado para exportarlo."))
            else:

                #Comienzo del comprobante
                comp = d.createElement('ComproImportados.CompItem')

                #number
                nro = d.createElement('CompNumero')
                list_nro = str(mov.name).split('/')
                compnro = str(list_nro[1][2])+str(list_nro[1][3])+str(list_nro[2])
                nro.appendChild(d.createTextNode(compnro))
                comp.appendChild(nro)

                #year and month
                year = d.createElement('CompAno')
                list_date = str(mov.date).split('-')
                compyear = str(list_date[0])
                year.appendChild(d.createTextNode(compyear))
                comp.appendChild(year)
                month = d.createElement('CompMes')
                compmonth = str(list_date[1])
                month.appendChild(d.createTextNode(compmonth))
                comp.appendChild(month)

                #subsystem Todo arreglar el subsistema porque no se como es ahora
                subsystem = d.createElement('CompSubsi')
                subsystem.appendChild(d.createTextNode('01'))
                comp.appendChild(subsystem)

                #description
                description = d.createElement('CompDescripcion')
                if len(str(mov.narration)) > 35:
                    compdescripcion = str(mov.narration)[0:35]
                else:
                    compdescripcion = str(mov.narration)
                description.appendChild(d.createTextNode(compdescripcion))
                comp.appendChild(description)

                #date
                date = d.createElement('CompFecha')
                compdate = str(list_date[2])+'/'+str(list_date[1])+'/'+str(list_date[0])
                date.appendChild(d.createTextNode(compdate))
                comp.appendChild(date)

                #partidas
                partidas = d.createElement('Partidas')
                comp.appendChild(partidas)

                #comprobante partidas
                comp_partidas = d.createElement('ComproImportados.CompItem.PartidasItem')
                partidas.appendChild(comp_partidas)

                for l in mov.line_id:
                    account = []
                    account_account = account_account_obj.browse(cr, uid, l.account_id.id, context)
                    while account_account.id != 0:
                        account.append(account_account.user_code)
                        account_account = account_account_obj.browse(cr, uid, account_account.parent_id.id)

                    #partida cuenta
                    partida_cuenta = d.createElement('PartCuenta')
                    cuenta = account[len(account)-2]
                    partida_cuenta.appendChild(d.createTextNode(str(cuenta)))
                    comp_partidas.appendChild(partida_cuenta)

                    #partida sub cuenta
                    partida_sub_cuenta = d.createElement('PartSubCuenta')
                    if len(account) > 2:
                        subcuenta = account[len(account)-3]
                    else:
                        subcuenta = ''
                    partida_sub_cuenta.appendChild(d.createTextNode(str(subcuenta)))
                    comp_partidas.appendChild(partida_sub_cuenta)

                    #partida sub control
                    partida_sub_control = d.createElement('PartSubControl')
                    if len(account) > 3:
                        subcontrol = account[len(account)-4]
                    else:
                        subcontrol = ''
                    partida_sub_control.appendChild(d.createTextNode(str(subcontrol)))
                    comp_partidas.appendChild(partida_sub_control)

                    #partida analisis
                    partida_analisis = d.createElement('PartAnalisis')
                    if len(account) > 4:
                        subanalisis = account[len(account)-5]
                    else:
                        subanalisis = ''
                    partida_analisis.appendChild(d.createTextNode(str(subanalisis)))
                    comp_partidas.appendChild(partida_analisis)

                    #partida importe
                    partida_importe = d.createElement('PartImporte')
                    if l.debit != 0:
                        importe = l.debit
                        cred_debit = 1
                    else:
                        importe = l.credit
                        cred_debit = 0
                    partida_importe.appendChild(d.createTextNode(str(importe)))
                    comp_partidas.appendChild(partida_importe)

                    #partida debito
                    partida_debito = d.createElement('PartDebito')
                    partida_debito.appendChild(d.createTextNode(str(cred_debit)))
                    comp_partidas.appendChild(partida_debito)

                    #partida oc
                    partida_oc = d.createElement('PartOC')
                    comp_partidas.appendChild(partida_oc)

                    #partida fijo
                    partida_fijo = d.createElement('PartFijo')
                    comp_partidas.appendChild(partida_fijo)

                    #partida cb
                    partida_cb = d.createElement('PartCB')
                    partida_cb.appendChild(d.createTextNode('0'))
                    comp_partidas.appendChild(partida_cb)

                raiz.appendChild(comp)


        d.appendChild(raiz)
        fich =  d.toxml('utf-8')

        string_io = StringIO.StringIO()
        string_io.write(fich)
        return base64.encodestring(string_io.getvalue())

    def _file_name(self, cr, uid, ids, context):
        """
        Determines the default file name of export process
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: ID of the plan selected
        @param context: A standard dictionary
        @return: The default name of the file
        """

        file_name = 'prueba.xml'
        return file_name

    _defaults = {
        'module_file': lambda s, cr, uid, c: s._encode(cr,uid,c['active_ids'],
                                                       c),
        'module_filename': lambda s, cr, uid, c:s._file_name(cr, uid,
                                                              c['active_ids'],
                                                              c),
    }
df_account_siscont_export()