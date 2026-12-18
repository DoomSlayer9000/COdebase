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


class df_account_versat_export(osv.osv_memory):
    """

    """
    _name = 'df.account.versat.export'
    _description = ""


    def fields_view_get(self, cr, uid, view_id=None,  view_type='form',
                        context=None,  toolbar=False, submenu=False):
        """
         Changes the view dynamically
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return: New arch of view.
        """
        if context is None:
            context={}
        res = super(df_account_versat_export, self).fields_view_get( cr,uid,
                                                                  view_id,
                                                                  view_type,
                                                                  context,
                                                                  toolbar,
                                                                  False)
        if ((context.get('active_model','') == 'account.move') \
                                    and (len(context['active_ids']) > 1)):
            raise osv.except_osv(_('ATTENTION:'),
            _('Please select only one account move.'))
        ids = context['active_ids']
        current = self.pool.get('account.move').browse(cr, uid, ids[0],
                                                         context)
        # if the state is approved or refused...
        if (current.state != 'posted'):
            raise osv.except_osv(_('ATTENTION:'),_('Please select only a account move'\
                                       ' in posted state.'))
        return res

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

        user = self.pool.get('res.users').browse(cr, uid, uid)
        cod = user.company_id.code_versat
        if cod == False:
            raise osv.except_osv(_("Error !"), _("The company must enter the code VERSAT"))


        move = self.pool.get('account.move').browse(cr, uid, context['active_ids'][0], context=context)

        list = (move.date).split('-')
        real_date = list[2]+'/'+list[1]+'/'+list[0]

        fich = ''
        fich += 'Cierre=NO'
        fich += '\n'
        fich += 'Numero='+str(move.name)
        fich += '\n'
        fich += 'Descrip='+str(move.narration)
        fich += '\n'
        fich += 'Fecha='+real_date
        fich += '\n'
        fich += 'Unidad='+cod
        fich += '\n'
        fich += 'Subsistema=Contabilidad'
        fich += '\n'
        fich += 'SumaClaves='
        fich += '\n'
        fich += 'Debitos='+str(move.amount)
        fich += '\n'
        fich += 'Creditos='+str(move.amount)
        fich += '\n'
        fich += 'Comentario='
        fich += '\n'
        fich += '[Pases]'
        fich += '\n'

        dicc_account = {}
        arreglo = []
        for l in move.line_id:
            if arreglo.count(l.account_id.code_complete) == 0:
                arreglo.append(l.account_id.code_complete)

            if not dicc_account.has_key(l.account_id.code_complete):
                if l.debit != 0:
                    if l.analytic_account_id:
                        parent_list=[]
                        for m in account_analytic_account_obj.browse(cr, uid, [l.analytic_account_id.id], context=context):
                            parent_list = [m.id]
                            parent = m.parent_id
                            while parent:
                                parent_list.append(parent.id)
                                parent = parent.parent_id

                        parent_list.reverse()

                        #para las cuentas analiticas en los pases
                        code = ''
                        for parent in parent_list:
                            account_analytic = account_analytic_account_obj.browse(cr, uid, parent)
                            if not str(account_analytic.code) == '00':
                                code = str(code) + str(account_analytic.code)

                        #para los elementos de gastos o indicadores en los pases
                        element = l.indicator_id.code

                        #para el saldo
                        amount = l.debit

                        #arreglo
                        arr = []
                        arr.append(l.debit)
                        arr.append(code)
                        arr.append(element)
                        arr.append(amount)
                        dicc_account[l.account_id.code_complete] = arr
                    else:
                        arr = []
                        arr.append(l.debit)
                        dicc_account[l.account_id.code_complete] = arr


                else:
                    if l.analytic_account_id:
                        parent_list=[]
                        for m in account_analytic_account_obj.browse(cr, uid, [l.analytic_account_id.id], context=context):
                            parent_list = [m.id]
                            parent = m.parent_id
                            while parent:
                                parent_list.append(parent.id)
                                parent = parent.parent_id

                        parent_list.reverse()

                        #para las cuentas analiticas en los pases
                        code = ''
                        for parent in parent_list:
                            account_analytic = account_analytic_account_obj.browse(cr, uid, parent)
                            if not str(account_analytic.code) == '00':
                                code = str(code) + str(account_analytic.code)

                        #para los elementos de gastos o indicadores en los pases
                        element = l.indicator_id.code

                        #para el saldo
                        amount = -l.credit

                        #arreglo
                        arr = []
                        arr.append(-l.credit)
                        arr.append(code)
                        arr.append(element)
                        arr.append(amount)
                        dicc_account[l.account_id.code_complete] = arr
                    else:
                        arr = []
                        arr.append(-l.credit)
                        dicc_account[l.account_id.code_complete] = arr
            else:
                if l.debit != 0:
                    if l.analytic_account_id != '':
                        parent_list=[]
                        for m in account_analytic_account_obj.browse(cr, uid, [l.analytic_account_id.id], context=context):
                            parent_list = [m.id]
                            parent = m.parent_id
                            while parent:
                                parent_list.append(parent.id)
                                parent = parent.parent_id

                        parent_list.reverse()

                        #para las cuentas analiticas en los pases
                        code = ''
                        for parent in parent_list:
                            account_analytic = account_analytic_account_obj.browse(cr, uid, parent)
                            if not str(account_analytic.code) == '00':
                                code = str(code) + str(account_analytic.code)

                        #para los elementos de gastos o indicadores en los pases
                        element = l.indicator_id.code

                        #para el saldo
                        amount = l.debit

                        #arreglo
                        array = dicc_account[l.account_id.code_complete]
                        saldo = l.debit + array[0]
                        array[0] = saldo
                        array.append(code)
                        array.append(element)
                        array.append(amount)
                        dicc_account[l.account_id.code_complete] = array
                    else:
                        arr = []
                        arr.append(l.debit)
                        dicc_account[l.account_id.code_complete] = arr
                else:
                    if l.analytic_account_id:
                        parent_list=[]
                        for m in account_analytic_account_obj.browse(cr, uid, [l.analytic_account_id.id], context=context):
                            parent_list = [m.id]
                            parent = m.parent_id
                            while parent:
                                parent_list.append(parent.id)
                                parent = parent.parent_id

                        parent_list.reverse()

                        #para las cuentas analiticas en los pases
                        code = ''
                        for parent in parent_list:
                            account_analytic = account_analytic_account_obj.browse(cr, uid, parent)
                            if not str(account_analytic.code) == '00':
                                code = str(code) + str(account_analytic.code)

                        #para los elementos de gastos o indicadores en los pases
                        element = l.indicator_id.code

                        #para el saldo
                        amount = -l.credit

                        #arreglo
                        array = dicc_account[l.account_id.code_complete]
                        saldo = -l.credit + array[0]
                        array[0] = saldo
                        array.append(code)
                        array.append(element)
                        array.append(amount)
                        dicc_account[l.account_id.code_complete] = array
                    else:
                        arr = []
                        arr.append(-l.credit)
                        dicc_account[l.account_id.code_complete] = arr




        #terminar de escribir en el fichero
        for a in arreglo:
            data = dicc_account[a]
            if len(data) == 1:
                fich += str(a)+ ' ,'+ str(data[0])
                fich += '\n'
            else:
                fich += str(a)+ ' ,'+ str(data[0])
                fich += '\n'
                fich += '('
                fich += '\n'
                x = len(data)
                ban = 1
                while ban < x:
                    fich += str(data[ban])+','+str(data[ban+1])+','+str(data[ban+2])
                    fich += '\n'
                    ban = ban + 3
                fich += ')'
                fich += '\n'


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

        move = self.pool.get('account.move').browse(cr, uid, context['active_ids'][0], context=context)
        file_name = str(move.name)+'.cmp'
        return file_name

    _defaults = {
        'module_file': lambda s, cr, uid, c: s._encode(cr,uid,c['active_ids'],
                                                       c),
        'module_filename': lambda s, cr, uid, c:s._file_name(cr, uid,
                                                              c['active_ids'],
                                                              c),
    }
df_account_versat_export()