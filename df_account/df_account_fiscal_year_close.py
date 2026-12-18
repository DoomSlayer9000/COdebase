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

from osv import fields, osv, orm
from tools.translate import _
from lxml import etree


class df_account_fiscalyear_close(osv.osv_memory):
    """
    Class purpose:
        - Desoft solution to use for Closes Account Fiscalyear and Generate Opening 
          entries for New Fiscalyear.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Closes Account Fiscalyear and 
          Generate Opening entries for New Fiscalyear of OpenERP.

    Inherited model:
        - account.fiscalyear.close

    Model Fields:
        - fy3_id: { type: (many2one), help: (The period that you want to close.) }

        - df_account_preview: { type: (one2many), help: (To realize operations before closing the accounts.) }

        - black_list: { type: (text), help: (List of the Account to Close) }

        - black_list_close: { type: (text), help: (List of the Account to Close) }

        - fy2_id: { type: (many2one), help: (The new fiscal year that you want to close.) }

        - period_id: { type: (many2one), help: (Opening Entries Period) }

    Related Views:
        - df_view_account_fiscalyear_close: {type : (form), inherit_id : (account.view_account_fiscalyear_close), redefinition_type: (after) }

    """
    name = "account.fiscalyear.close"
    _inherit = "account.fiscalyear.close"
    _description = "Fiscalyear Close"

    _columns = {
    'fy3_id': fields.many2one('account.period', \
    _('Close Entries Period.'), required=False, \
        help="The period that you want to close."),
    'df_account_preview': fields.one2many('df.account.fiscal.year.preview',
    'df_fiscal_year',
    _('Account Adjusts Operations.'), \
        help="To realize operations before closing the accounts."),
    'black_list':
                fields.text("List Account to Close", required=False,
                            invisible=True),
    'black_list_close':
                fields.text("List Close Account", required=False,
                            invisible=True),
    'fy2_id': fields.many2one('account.fiscalyear', \
                             'New Fiscal Year', required=False),
    'period_id': fields.many2one('account.period', 'Opening Entries Period',
                                 required=False),
    }

    _defaults = {
    'report_name': _('End of Fiscal Year Entry'),
    }

    def onchange_account_preview(self, cr, uid, ids, df_account_preview,
                                 context=None):
        '''
        Function onchange_account_preview: This function runs each time the account is changed prior. 
                                            The same save blacklisted selected accounts.

        @pararm df_account_preview: Account Preview Select

        @return: Returns a dict that contains the values of the black list.
                 type: dict
        '''
        res = {'value': {}}
        list_account = {}
        list_account_close = {}
        if context is None:
            context = {}
        if  df_account_preview:
            for x in df_account_preview:
                if x[2].has_key("close_account") and x[2].has_key("account_to_close"):
                    list_account_close[x[2]['close_account']] = True
                    list_account[x[2]['account_to_close']] = True
            black_list = list_account.keys()
            black_list_close = list_account_close.keys()
            res['value']['black_list'] = black_list
            res['value']['black_list_close'] = black_list_close
        return res

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating the 
                                  view for account.fiscalyeal.close model.

        @pararm view_id: Model View.

        @pararm view_type: Model Type View.

        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        if context is None:
            context = {}
        res = super(df_account_fiscalyear_close, self).fields_view_get(cr, uid,
                                                            view_id, view_type,
                                                            context=context,
                                                            toolbar=toolbar,
                                                            submenu=submenu)
        if view_type == 'form':
            doc = etree.XML(res['arch'])
            # For nominal close and account adjustment 
            if context.has_key('nature'):
                if context['nature']=='nominal':
                    nodes_separator = doc.xpath(
                                "//separator[@name='df_account_separator']")
                    for node_separator in nodes_separator:
                        node_separator.set('invisible', "True")
                        orm.setup_modifiers(node_separator, None,
                                        context=context, in_tree_view=False)
                    nodes_tree = doc.xpath(
                                        "//field[@name='df_account_preview']")
                    for node_tree in nodes_tree:
                            node_tree.set('invisible', "True")
                            orm.setup_modifiers(node_tree, None,
                                        context=context, in_tree_view=False)
                    nodes_fy2_id = doc.xpath(
                                            "//field[@name='fy2_id']")
                    for node_fy2_id in nodes_fy2_id:
                            node_fy2_id.set('invisible', "True")
                            orm.setup_modifiers(node_fy2_id, None,
                                        context=context, in_tree_view=False)
                    nodes_period_id = doc.xpath(
                                            "//field[@name='period_id']")
                    for node_period_id in nodes_period_id:
                            node_period_id.set('invisible', "True")
                            orm.setup_modifiers(node_period_id, None,
                                        context=context, in_tree_view=False)
                    nodes_fy3_id = doc.xpath(
                                            "//field[@name='fy3_id']")
                    for node_fy3_id in nodes_fy3_id:
                            node_fy3_id.set('required', "True")
                            orm.setup_modifiers(node_fy3_id, None,
                                        context=context, in_tree_view=False)
                    nodes_countervalue = doc.xpath("//field[@name='journal_id']")
                    for node in nodes_countervalue:
                            node.set('string', _("Close Diary"))
                            orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                    nodes_label_name = doc.xpath("//label[1]")
                    for node in nodes_label_name:
                        if node.get('string', False):
                            node.set('string', _("This wizard will generate the end of year journal entries of selected fiscal year. Note that you can run this wizard many times for the same fiscal year: simply on the information search will change the result."))
                            orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                    nodes_separator2_name = doc.xpath("//separator[1]")
                    for node in nodes_separator2_name:
                            node.set('string', _("Generate Nominal Close"))
                            orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                else:
                    nodes_fy2_id = doc.xpath(
                                        "//field[@name='fy2_id']")
                    for node_fy2_id in nodes_fy2_id:
                            node_fy2_id.set('invisible', "True")
                            orm.setup_modifiers(node_fy2_id, None,
                                        context=context, in_tree_view=False)
                    nodes_period_id = doc.xpath(
                                            "//field[@name='period_id']")
                    for node_period_id in nodes_period_id:
                            node_period_id.set('invisible', "True")
                            orm.setup_modifiers(node_period_id, None,
                                        context=context, in_tree_view=False)
                    nodes_fy3_id = doc.xpath(
                                            "//field[@name='fy3_id']")
                    for node_fy3_id in nodes_fy3_id:
                            node_fy3_id.set('required', "True")
                            orm.setup_modifiers(node_fy3_id, None, context=context,
                                                            in_tree_view=False)
                    nodes_countervalue = doc.xpath("//field[@name='journal_id']")
                    for node in nodes_countervalue:
                            node.set('string', _("Close Journal"))
                            orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                    nodes_label_name = doc.xpath("//label[1]")
                    for node in nodes_label_name:
                        if node.get('string', False):
                            node.set('string', _("This wizard will generate the end of year journal entries of selected fiscal year for all real accounts, once determining the enterprise result in the closing nominal account in the selected fiscal year."))
                            orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False) 

                    nodes_separator2_name = doc.xpath("//separator[1]")
                    for node in nodes_separator2_name:
                            node.set('string', _("Generate Account Adjust"))
                            orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)                         
            else:
                # For opening entries
                nodes_separator = doc.xpath(
                                    "//separator[@name='df_account_separator']")
                for node_separator in nodes_separator:
                    node_separator.set('invisible', "True")
                    orm.setup_modifiers(node_separator, None, context=context,
                                                    in_tree_view=False)
                nodes_tree = doc.xpath(
                                        "//field[@name='df_account_preview']")
                for node_tree in nodes_tree:
                        node_tree.set('invisible', "True")
                        orm.setup_modifiers(node_tree, None, context=context,
                                                        in_tree_view=False)
                nodes_fy2_id = doc.xpath(
                                        "//field[@name='fy2_id']")
                for node_fy2_id in nodes_fy2_id:
                        node_fy2_id.set('required', "True")
                        orm.setup_modifiers(node_fy2_id, None, context=context,
                                                        in_tree_view=False)
                nodes_period_id = doc.xpath(
                                        "//field[@name='period_id']")
                for node_period_id in nodes_period_id:
                        node_period_id.set('required', "True")
                        orm.setup_modifiers(node_period_id, None, context=context,
                                                        in_tree_view=False)
                nodes_fy3_id = doc.xpath(
                                        "//field[@name='fy3_id']")
                for node_fy3_id in nodes_fy3_id:
                        node_fy3_id.set('required', "True")
                        orm.setup_modifiers(node_fy3_id, None, context=context,
                                                        in_tree_view=False)
                nodes_journal_id = doc.xpath("//field[@name='journal_id']")
                for node in nodes_journal_id:
                        node.set('string', _("Opening/Close Entries Journal"))
                        orm.setup_modifiers(node, None, context=context,
                                                        in_tree_view=False)
        res['arch'] = etree.tostring(doc)
        return res

    def separate_account_for_currency (self, resultados):
        '''
        Function separate_account_for_currency: This function is responsible
                                                of separate the accounts by currency.

        @pararm resultados: Account Results.
                type: list

        @return: Returns list
                 type: list
        '''
        cnominal_account = []
        for element in resultados:
            post = self.find_currency (str(element[len(element)-1]), cnominal_account)
            #Es que existe la moneda y actualizo en su posición
            if post != -1:
                acurrency = cnominal_account[post]
                acurrency[str(element[len(element)-1])].append(element)
                cnominal_account[post] = acurrency
            else:
                cnominal_account.append({str(element[len(element)-1]): [element]})
        return cnominal_account


    def find_currency (self, element, cnominal_account):
        '''
        Function find_currency: This function is responsible search if the 
                                currency of the account in the account list.

        @pararm element: Account Element.
                type: disc
        
        @pararm cnominal_account: Account Results.
                type: list

        @return: Returns position of the element in the cnominal_account
                 type: int
        '''
        for s in range(len(cnominal_account)):
            if cnominal_account[s].has_key(element):
                return s
        return -1

    def nominalCloseComplete(self, id_fy_close, id_fy_close_period, id_fy_journal, cr, uid, ids, context=None):
        '''
        Function nominalCloseComplete: This function is responsible for closing the nominal account referring 
                                       to the account closure. Also closes the account of the end of fiscal 
                                       year and ultimately determines the outcome of the fiscal year.

        @pararm id_fy_close: Fiscal Year Close ID.

        @pararm id_fy_close_period: Fiscal Year Period Close ID.

        @pararm id_fy_journal: Fiscal Year Journal ID.

        @return: Returns true
                 type: bool
        '''
        obj_acc_period = self.pool.get('account.period')
        obj_acc_fiscalyear = self.pool.get('account.fiscalyear')
        obj_acc_journal = self.pool.get('account.journal')
        obj_acc_move = self.pool.get('account.move')
        obj_acc_move_line = self.pool.get('account.move.line')
        obj_acc_account = self.pool.get('account.account')
        obj_acc_journal_period = self.pool.get('account.journal.period')
        obj_acc_company = self.pool.get('res.company')
        
        currency_obj = self.pool.get('res.currency')

        period = obj_acc_period.browse(cr, uid, id_fy_close_period, context=context)
        old_fyear = obj_acc_fiscalyear.browse(cr, uid, id_fy_close, context=context)

        new_journal = id_fy_journal
        new_journal = obj_acc_journal.browse(cr, uid, new_journal, context=context)
        company_id = new_journal.company_id.id
        company_obj = obj_acc_company.browse(cr, uid, company_id,
                                             context=context)
        if not new_journal.default_credit_account_id or not new_journal.default_debit_account_id:
            raise osv.except_osv(_('UserError'),
                    _('The journal must have default credit and debit account'))
        if (not new_journal.centralisation) or new_journal.entry_posted:
            raise osv.except_osv(_('UserError'),
                    _('The journal must have centralised counterpart without the Skipping draft state option checked!'))

        #delete existing move and move lines if any
        move_ids = obj_acc_move.search(cr, uid, [
            ('journal_id', '=', new_journal.id), ('period_id', '=', period.id)])
        if move_ids:
            move_line_ids = obj_acc_move_line.search(cr, uid, [('move_id', 'in', move_ids)])
            obj_acc_move_line._remove_move_reconcile(cr, uid, move_line_ids, context=context)
            obj_acc_move_line.unlink(cr, uid, move_line_ids, context=context)
            obj_acc_move.unlink(cr, uid, move_ids, context=context)
        
        #Actualizo el contexto para evitar la centralización del movimiento
        context.update({'is_not_centralise': True})

        #create the opening move
        vals = {
            'name': '/',
            'ref': '',
            'period_id': period.id,
            'date': period.date_start,
            'journal_id': new_journal.id,
            'narration': 'Asiento de Cierre Nominal',
            'is_fiscalyear_close': True
        }
        ##################### --- Nominal Method --- ####################        
        cr.execute('''
            SELECT a.id
            FROM account_account a
            LEFT JOIN account_account_type t ON (a.user_type = t.id)
            WHERE a.active
              AND a.type != 'view'
              AND a.company_id = %s
              AND t.close_method = %s''', (company_id, 'cnominal', ))
        account_ids = map(lambda x: x[0], cr.fetchall())

        if account_ids:
                debito_currency_company = 0
                credito_currency_company = 0
                move_id_cnominal = obj_acc_move.create(cr, uid, vals,
                                                       context=context)
                #Creo el disc de los move line que voy a crear
                create_move_line = {'1':[], '2':[], '3':[]}
                
                #Obtengo el conjunto de cuentas con las monedas
                cr.execute('''
                       SELECT 'Cierre '|| move_line.account_id, %s, %s, 
                              case when SUM(move_line.debit) - SUM(move_line.credit) > 0 then SUM(move_line.debit) - SUM(move_line.credit) else 0 end, 
                              case when SUM(move_line.debit) - SUM(move_line.credit) < 0 then SUM(move_line.credit) - SUM(move_line.debit) else 0 end, account_id,
                              %s, %s, account.currency_id
                       FROM account_move_line as move_line, account_account as account
                       WHERE account.id = move_line.account_id and 
                             move_line.account_id IN %s 
                       GROUP BY 'Cierre '|| move_line.account_id, move_line.account_id, account.currency_id
                       HAVING SUM(move_line.debit) - SUM(move_line.credit) <> 0''',
                       (new_journal.id, period.date_start, period.id,
                        move_id_cnominal, tuple(account_ids),))
                resultados = map(lambda x: x, cr.fetchall())
                #Es necesario separar el resultado por monedas
                cnominal_account = self.separate_account_for_currency (resultados)
                
                #Realizo un recorrido para cada moneda
                for element in cnominal_account:
                    currency = eval (element.keys()[0])
                    element_currency = element.values()[0]
                    
                    debito_currency = 0
                    credito_currency = 0
                    #Realizo un recorrido por el listado de las cuentas
                    for item_currency in element_currency:
                        debito_currency = debito_currency + item_currency[3]
                        credito_currency = credito_currency + item_currency[4]
                        
                        debito_currency_company = debito_currency_company + item_currency[3]
                        credito_currency_company = credito_currency_company + item_currency[4]
                    
                    if credito_currency != 0:
                        #Analizo si la moneda es distinta a la de la compañía
                        if currency != None:
                            #Convierto el credito a la moneda del conjunto de cuenta
                            #context.update({'date': rate_date})
                            value_currency_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                                        currency, 
                                                                                        credito_currency,
                                                                                        context=context)
                            move_line_vals = {'name' : "Cierre Nominal", 
                                              'journal_id' : new_journal.id, 
                                              'credit' : credito_currency,
                                              'debit' : 0, 
                                              'account_id' : new_journal.default_credit_account_id.id, 
                                              'period_id' : period.id, 
                                              'date' : period.date_start, 
                                              'move_id' : move_id_cnominal, 
                                              'company_id' : company_id,
                                               'currency_id': currency,
                                               'amount_currency': value_currency_account * -1}
                            create_move_line['1'].append(move_line_vals)
                        else:
                            move_line_vals = {'name' : "Cierre Nominal", 
                                              'journal_id' : new_journal.id, 
                                              'credit' : credito_currency,
                                              'debit' : 0, 
                                              'account_id' : new_journal.default_credit_account_id.id, 
                                              'period_id' : period.id, 
                                              'date' : period.date_start, 
                                              'move_id' : move_id_cnominal, 
                                              'company_id' : company_id}
                            obj_acc_move_line.create(cr, uid, move_line_vals, context)
                            create_move_line['1'].append(move_line_vals)
                    if debito_currency != 0:
                        #Analizo si la moneda es distinta a la de la compañía
                        if currency != None:
                            #Convierto el credito a la moneda del conjunto de cuenta
                            #context.update({'date': rate_date})
                            value_currency_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                                        currency, 
                                                                                        debito_currency,
                                                                                        context=context)
                            move_line_vals = {'name' : "Cierre Nominal", 
                                              'journal_id' : new_journal.id, 
                                              'credit' : 0, 
                                              'debit' : debito_currency, 
                                              'account_id' : new_journal.default_credit_account_id.id, 
                                              'period_id' : period.id, 
                                              'date' : period.date_start, 
                                              'move_id' : move_id_cnominal, 
                                              'company_id' : company_id,
                                              'currency_id': currency,
                                              'amount_currency': value_currency_account}
                            create_move_line['1'].append(move_line_vals)
                        else:
                            move_line_vals = {'name' : "Cierre Nominal", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : 0,
                                      'debit' : debito_currency, 
                                      'account_id' : new_journal.default_credit_account_id.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id_cnominal, 
                                      'company_id' : company_id}
                            create_move_line['1'].append(move_line_vals)
                
                cr.execute('''SELECT 'Cierre '|| account_id, %s, %s, case when SUM(debit) - SUM(credit) > 0 then SUM(debit) - SUM(credit) else 0 end, 
                   case when SUM(debit) - SUM(credit) < 0 then SUM(credit) - SUM(debit) else 0 end, account_id,
                   %s, %s, 'valid'
                   FROM account_move_line
                   WHERE account_id IN %s 
                   GROUP BY 'Cierre '|| account_id, account_id
                   HAVING SUM(debit) - SUM(credit) <> 0''',
                   (new_journal.id, period.date_start, period.id,
                    move_id_cnominal, tuple(account_ids),))
                move_lines_values = map(lambda x: x, cr.fetchall())
                for movlv in move_lines_values:
                    #Cargo la cuenta
                    account_obj = obj_acc_account.browse(cr, uid, movlv[5],
                                                         context=context)
                    #Analizo si la cuenta tiene una moneda secundaria
                    if account_obj.currency_id:
                        #Convierto el credito a la moneda de la cuenta
                        #context.update({'date': rate_date})
                        credit_currency_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                                        account_obj.currency_id.id, 
                                                                                        movlv[3],
                                                                                        context=context)
                        debit_currency_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                                        account_obj.currency_id.id, 
                                                                                        movlv[4],
                                                                                        context=context)
                        move_line_vals = {'name' : "Cierre Nominal", 
                                          'journal_id' : movlv[1], 
                                          'credit' : movlv[3], 'debit' : movlv[4], 
                                          'account_id' : movlv[5], 
                                          'period_id' : movlv[6], 
                                          'date' : movlv[2], 
                                          'move_id' : int(move_id_cnominal), 
                                          'company_id' : company_id,
                                          'currency_id': account_obj.currency_id.id,
                                          'amount_currency': (credit_currency_account * -1) if movlv[3] > 0 else debit_currency_account}
                        create_move_line['2'].append(move_line_vals)
                    else:
                        move_line_vals = {'name' : "Cierre Nominal", 
                                          'journal_id' : movlv[1], 
                                          'credit' : movlv[3], 'debit' : movlv[4], 
                                          'account_id' : movlv[5], 
                                          'period_id' : movlv[6], 
                                          'date' : movlv[2], 
                                          'move_id' : int(move_id_cnominal), 
                                          'company_id' : company_id}
                        create_move_line['2'].append(move_line_vals)
                
                ##################### --- Results Method --- ###########################
                if debito_currency_company - credito_currency_company != 0:
                    if not company_obj.property_profit_account or not company_obj.property_loss_account:
                        raise osv.except_osv(_('UserError'),
                                             _('The company must have default '
                                               'profit and loss account.\n'
                                               'Please check of operation.'))
                    if debito_currency_company - credito_currency_company > 0:
                        move_line_vals = {'name' : "Cierre Resultado", 
                                          'journal_id' : new_journal.id, 
                                          'credit' : debito_currency_company - credito_currency_company,
                                          'debit' : 0, 
                                          'account_id' : new_journal.default_credit_account_id.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id_cnominal, 
                                          'company_id' : company_id}
                        create_move_line['3'].append(move_line_vals)
                        move_line_vals = {'name' : "Cierre Resultado", 
                                          'journal_id' : new_journal.id, 
                                          'credit' : 0,
                                          'debit' : debito_currency_company - credito_currency_company, 
                                          'account_id' : company_obj.property_loss_account.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id_cnominal, 
                                          'company_id' : company_id}
                        create_move_line['3'].append(move_line_vals)
                    elif credito_currency_company - debito_currency_company:
                        move_line_vals = {'name' : "Cierre Resultado", 
                                          'journal_id' : new_journal.id, 
                                          'credit' : 0,
                                          'debit' : credito_currency_company - debito_currency_company, 
                                          'account_id' : new_journal.default_credit_account_id.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id_cnominal, 
                                          'company_id' : company_id}
                        create_move_line['3'].append(move_line_vals)
                        move_line_vals = {'name' : "Cierre Resultado", 
                                          'journal_id' : new_journal.id,
                                          'credit' : credito_currency_company - debito_currency_company,
                                          'debit' : 0, 
                                          'account_id' : company_obj.property_profit_account.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id_cnominal, 
                                          'company_id' : company_id}
                        create_move_line['3'].append(move_line_vals)
                ##################### --- End of Results Method --- ####################
                
                #Creo las lineas de movimiento para el paso 1
                for move_line_vals in create_move_line['1']:
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                    
                #Creo las lineas de movimiento para el paso 2
                for move_line_vals in create_move_line['2']:
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                
                #Creo las lineas de movimiento para el paso 3
                for move_line_vals in create_move_line['3']:
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
        
        #Actualizo el tipo de cierre fiscal
        self.pool.get('account.fiscalyear').write(cr, uid, [old_fyear.id], {'fiscalyear_close_flag': '1'}, context=context)
        
        return True

    def adjustMethod(self, id_fy_close, id_fy_close_period, id_fy_journal, data_id, cr, uid, ids, context=None):
        '''
        Function adjustMethod: This function adjusts the actual accounts to close the fiscal year.

        @pararm id_fy_close: Fiscal Year Close ID.

        @pararm id_fy_close_period: Fiscal Year Period Close ID.

        @pararm id_fy_journal: Fiscal Year Journal ID.

        @pararm data_id: Data ID.

        @return: Returns true
                 type: bool
        '''
        obj_acc_period = self.pool.get('account.period')
        obj_acc_fiscalyear = self.pool.get('account.fiscalyear')
        obj_acc_journal = self.pool.get('account.journal')
        obj_acc_move = self.pool.get('account.move')
        obj_acc_move_line = self.pool.get('account.move.line')
        obj_acc_account = self.pool.get('account.account')
        obj_acc_journal_period = self.pool.get('account.journal.period')
        obj_acc_company = self.pool.get('res.company')
        obj_acc_account_preview = self.pool.get('df.account.fiscal.year.preview')
        currency_obj = self.pool.get('res.currency')

        period = obj_acc_period.browse(cr, uid, id_fy_close_period, context=context)
        old_fyear = obj_acc_fiscalyear.browse(cr, uid, id_fy_close, context=context)

        new_journal = id_fy_journal
        new_journal = obj_acc_journal.browse(cr, uid, new_journal, context=context)
        company_id = new_journal.company_id.id
        company_obj = obj_acc_company.browse(cr, uid, company_id,
                                             context=context)
        if not new_journal.default_credit_account_id or not new_journal.default_debit_account_id:
            raise osv.except_osv(_('UserError'),
                    _('The journal must have default credit and debit account'))
        if (not new_journal.centralisation) or new_journal.entry_posted:
            raise osv.except_osv(_('UserError'),
                    _('The journal must have centralised counterpart without the Skipping draft state option checked!'))
        move_ids = obj_acc_move.search(cr, uid, [
            ('journal_id', '=', new_journal.id), ('period_id', '=', period.id)])
        if move_ids:
            move_line_ids = obj_acc_move_line.search(cr, uid, [('move_id', 'in', move_ids)])
            obj_acc_move_line._remove_move_reconcile(cr, uid, move_line_ids, context=context)
            obj_acc_move_line.unlink(cr, uid, move_line_ids, context=context)
            obj_acc_move.unlink(cr, uid, move_ids, context=context)
        #create the opening move
        vals = {
            'name': '/',
            'ref': '',
            'period_id': period.id,
            'date': period.date_start,
            'journal_id': new_journal.id,
            'narration': 'Asiento de Ajuste',
            'is_fiscalyear_close': True
        }
        #################### --- Adjust Close --- #######################
        move_id = obj_acc_move.create(cr, uid, vals, context=context)
        account_preview = obj_acc_account_preview.search(cr, uid,
                                            [('df_fiscal_year', '=', data_id)])
        account_preview_obj = obj_acc_account_preview.browse(cr, uid,
                                                             account_preview,
                                                             context=context)
        
        #Actualizo el contexto para evitar la centralización del movimiento
        context.update({'is_not_centralise': True})
        
        for account_obj in account_preview_obj:
            if account_obj.account_to_close.balance < 0:
                 #La cuenta a cerrar no puede tener una divisa si la cuenta de cierrar la tiene
                 if not account_obj.account_to_close.currency_id and \
                    account_obj.close_account.currency_id:
                     raise osv.except_osv(_('UserError'),
                                          _('Error in Operation Adjustment Account: "% s". '
                                            'If the account does not have to close then the secondary currency '
                                            'Closing account must also have a secondary currency.\n'
                                            'Please check of operation.') % account_obj.detail_account)
                 #La cuenta a cerrar tiene una divisa deve ser la misma que la cuenta de cierre
                 elif account_obj.account_to_close.currency_id and \
                      account_obj.close_account.currency_id:
                     if account_obj.close_account.currency_id != account_obj.account_to_close.currency_id:
                         raise osv.except_osv(_('UserError'),
                                              _('Error in Operation Adjustment Account: "% s". '
                                                'If the account is closed then a secondary currency, '
                                                'secondary currency to Close Account Closing Account and must be the same.\n'
                                                'Please check of operation.') % account_obj.detail_account)
                     else:
                         #Convierto el valor el balance a la moneda de la cuenta
                         #context.update({'date': rate_date})
                         ajust_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id, 
                                                                               account_obj.account_to_close.currency_id.id, 
                                                                               account_obj.account_to_close.balance,
                                                                               context=context)
                         #Valido que el valor ajustado sea menor que el valance
                         if account_obj.df_account_adjust_value > ((ajust_account) * -1):
                             raise osv.except_osv(_('UserError'),
                                                  _('The amount can not be greater than the account balance.'))
                         else:
                             #Convierto el valor ajustado a la moneda de la compañia
                             #context.update({'date': rate_date})
                             ajust_value_company = self.pool.get('res.currency').compute(cr, uid, account_obj.account_to_close.currency_id.id,
                                                                                         company_obj.currency_id.id, 
                                                                                         account_obj.df_account_adjust_value,
                                                                                         context=context)
                             #Creo la linea para la cuenta con la moneda secundaria
                             move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                               'journal_id' : new_journal.id, 
                                               'credit' : ajust_value_company,
                                               'debit' : 0, 
                                               'account_id' : account_obj.close_account.id,
                                               'period_id' : period.id, 
                                               'date' : period.date_start, 
                                               'move_id' : move_id, 
                                               'company_id' : company_id,
                                               'currency_id': account_obj.close_account.currency_id.id,
                                               'amount_currency': account_obj.df_account_adjust_value * -1}
                             obj_acc_move_line.create(cr, uid, move_line_vals, context)
                             #Creo la linea para la cuenta con la moneda secundaria
                             move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                          'journal_id' : new_journal.id, 
                                          'credit' : 0,
                                          'debit' : ajust_value_company, 
                                          'account_id' : account_obj.account_to_close.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id, 
                                          'company_id' : company_id,
                                          'currency_id': account_obj.account_to_close.currency_id.id,
                                          'amount_currency': account_obj.df_account_adjust_value}
                             obj_acc_move_line.create(cr, uid, move_line_vals, context)
                 #La cuenta a cerrar tiene una moneda y la cuenta de cierre no tiene moneda
                 elif account_obj.account_to_close.currency_id and \
                      not account_obj.close_account.currency_id:
                     #Convierto el blance a la moneda de la cuenta
                     #context.update({'date': rate_date})
                     ajust_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                           account_obj.account_to_close.currency_id.id, 
                                                                           account_obj.account_to_close.balance,
                                                                           context=context)
                     #Valido que el valor ajustado sea menor que el valance
                     if account_obj.df_account_adjust_value > ((ajust_account) * -1):
                         raise osv.except_osv(_('UserError'),
                                              _('The amount can not be greater than the account balance.'))
                     else:
                         #Convierto el valor ajustado a la moneda de la compañia
                         #context.update({'date': rate_date})
                         ajust_value_company = self.pool.get('res.currency').compute(cr, uid, account_obj.account_to_close.currency_id.id,
                                                                                     company_obj.currency_id.id, 
                                                                                     account_obj.df_account_adjust_value,
                                                                                     context=context)
                         #Creo la linea para la cuenta sin moneda secundaria
                         move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                           'journal_id' : new_journal.id, 
                                           'credit' : ajust_value_company,
                                           'debit' : 0, 
                                           'account_id' : account_obj.close_account.id, 
                                           'period_id' : period.id, 
                                           'date' : period.date_start, 
                                           'move_id' : move_id, 
                                           'company_id' : company_id,
                                           'currency_id': account_obj.account_to_close.currency_id.id,
                                           'amount_currency': account_obj.df_account_adjust_value * -1}
                         obj_acc_move_line.create(cr, uid, move_line_vals, context)
                         #Creo la linea para la cuenta con la moneda secundaria
                         move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                      'journal_id' : new_journal.id, 
                                      'credit' : 0,
                                      'debit' : ajust_value_company, 
                                      'account_id' : account_obj.account_to_close.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id, 
                                      'company_id' : company_id,
                                      'currency_id': account_obj.account_to_close.currency_id.id,
                                      'amount_currency': account_obj.df_account_adjust_value}
                         obj_acc_move_line.create(cr, uid, move_line_vals, context)
                 #La cuenta a cerrar tiene una moneda y la cuenta de cierre tiene una moneda
                 elif not account_obj.account_to_close.currency_id and \
                      not account_obj.close_account.currency_id:
                    if account_obj.df_account_adjust_value > ((account_obj.account_to_close.balance) * -1):
                            raise osv.except_osv(_('UserError'),
                            _('The amount can not be greater than the account balance.'))
                    else:
                        move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                          'journal_id' : new_journal.id, 
                                          'credit' : account_obj.df_account_adjust_value,
                                          'debit' : 0, 
                                          'account_id' : account_obj.close_account.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id, 
                                          'company_id' : company_id}
                        obj_acc_move_line.create(cr, uid, move_line_vals, context)
                        move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                          'journal_id' : new_journal.id, 
                                          'credit' : 0,
                                          'debit' : account_obj.df_account_adjust_value, 
                                          'account_id' : account_obj.account_to_close.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id, 
                                          'company_id' : company_id}
                        obj_acc_move_line.create(cr, uid, move_line_vals, context)
            elif account_obj.account_to_close.balance > 0:
                #La cuenta a cerrar no puede tener una divisa si la cuenta de cierrar la tiene
                 if not account_obj.account_to_close.currency_id and \
                    account_obj.close_account.currency_id:
                     raise osv.except_osv(_('UserError'),
                                          _('Error in Operation Adjustment Account: "% s". '
                                            'If the account does not have to close then the secondary currency '
                                            'Closing account must also have a secondary currency.\n'
                                            'Please check of operation.') % account_obj.detail_account)
                 #La cuenta a cerrar tiene una divisa deve ser la misma que la cuenta de cierre
                 elif account_obj.account_to_close.currency_id and \
                      account_obj.close_account.currency_id:
                     if account_obj.close_account.currency_id != account_obj.account_to_close.currency_id:
                         raise osv.except_osv(_('UserError'),
                                              _('Error in Operation Adjustment Account: "% s". '
                                                'If the account is closed then a secondary currency, '
                                                'secondary currency to Close Account Closing Account and must be the same.\n'
                                                'Please check of operation.') % account_obj.detail_account)
                     else:
                         #Convierto el balance a la moneda de la cuenta
                         #context.update({'date': rate_date})
                         ajust_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                                     account_obj.account_to_close.currency_id.id, 
                                                                                     account_obj.account_to_close.balance,
                                                                                     context=context)
                         #Valido que el valor ajustado sea menor que el valance
                         if account_obj.df_account_adjust_value > (ajust_account):
                             raise osv.except_osv(_('UserError'),
                                                  _('The amount can not be greater than the account balance.'))
                         else:
                             #Convierto el valor ajustado a la moneda de la compañia
                             #context.update({'date': rate_date})
                             ajust_value_company = self.pool.get('res.currency').compute(cr, uid, account_obj.account_to_close.currency_id.id,
                                                                                         company_obj.currency_id.id, 
                                                                                         account_obj.df_account_adjust_value,
                                                                                         context=context)
                             #Creo la linea para la cuenta con la moneda secundaria
                             move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                               'journal_id' : new_journal.id,
                                               'credit' : 0, 
                                               'debit' : ajust_value_company,
                                               'account_id' : account_obj.close_account.id,
                                               'period_id' : period.id, 
                                               'date' : period.date_start, 
                                               'move_id' : move_id, 
                                               'company_id' : company_id,
                                               'currency_id': account_obj.close_account.currency_id.id,
                                               'amount_currency': account_obj.df_account_adjust_value}
                             obj_acc_move_line.create(cr, uid, move_line_vals, context)
                             #Creo la linea para la cuenta con la moneda secundaria
                             move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                          'journal_id' : new_journal.id, 
                                          'debit' : 0,
                                          'credit' : ajust_value_company, 
                                          'account_id' : account_obj.account_to_close.id, 
                                          'period_id' : period.id, 
                                          'date' : period.date_start, 
                                          'move_id' : move_id, 
                                          'company_id' : company_id,
                                          'currency_id': account_obj.account_to_close.currency_id.id,
                                          'amount_currency': account_obj.df_account_adjust_value * -1}
                             obj_acc_move_line.create(cr, uid, move_line_vals, context)
                 #La cuenta a cerrar tiene una moneda y la cuenta de cierre no tiene moneda
                 elif account_obj.account_to_close.currency_id and \
                      not account_obj.close_account.currency_id:
                     #Convierto el valor ajustado a la moneda de la compañia
                     #context.update({'date': rate_date})
                     ajust_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                           account_obj.account_to_close.currency_id.id, 
                                                                           account_obj.account_to_close.balance,
                                                                           context=context)
                     #Valido que el valor ajustado sea menor que el valance
                     if account_obj.df_account_adjust_value > (ajust_account):
                         raise osv.except_osv(_('UserError'),
                                              _('The amount can not be greater than the account balance.'))
                     else:
                         #Convierto el valor ajustado a la moneda de la compañia
                         #context.update({'date': rate_date})
                         ajust_value_company = self.pool.get('res.currency').compute(cr, uid, account_obj.account_to_close.currency_id.id,
                                                                                     company_obj.currency_id.id, 
                                                                                     account_obj.df_account_adjust_value,
                                                                                     context=context)
                         #Creo la linea para la cuenta sin moneda secundaria
                         move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                           'journal_id' : new_journal.id, 
                                           'debit' : ajust_value_company,
                                           'credit' : 0, 
                                           'account_id' : account_obj.close_account.id, 
                                           'period_id' : period.id, 
                                           'date' : period.date_start, 
                                           'move_id' : move_id, 
                                           'company_id' : company_id,
                                           'currency_id': account_obj.account_to_close.currency_id.id,
                                           'amount_currency': account_obj.df_account_adjust_value}
                         obj_acc_move_line.create(cr, uid, move_line_vals, context)
                         #Creo la linea para la cuenta con la moneda secundaria
                         move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                      'journal_id' : new_journal.id, 
                                      'debit' : 0,
                                      'credit' : ajust_value_company, 
                                      'account_id' : account_obj.account_to_close.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id, 
                                      'company_id' : company_id,
                                      'currency_id': account_obj.account_to_close.currency_id.id,
                                      'amount_currency': account_obj.df_account_adjust_value * -1}
                         obj_acc_move_line.create(cr, uid, move_line_vals, context)
                #La cuenta a cerrar tiene una moneda y la cuenta de cierre tiene una moneda
                 elif not account_obj.account_to_close.currency_id and \
                      not account_obj.close_account.currency_id:
                    if account_obj.df_account_adjust_value > (account_obj.account_to_close.balance):
                            raise osv.except_osv(_('UserError'),
                            _('The amount can not be greater than the account balance.'))
                    else:
                        move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                      'journal_id' : new_journal.id, 
                                      'credit' : 0, 'debit' : account_obj.df_account_adjust_value, 
                                      'account_id' : account_obj.close_account.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id, 
                                      'company_id' : company_id}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                    move_line_vals = {'name' : "Cierre Ajuste - "+account_obj.detail_account, 
                                      'journal_id' : new_journal.id, 
                                      'credit' : account_obj.df_account_adjust_value, 'debit' : 0, 
                                      'account_id' : account_obj.account_to_close.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id, 
                                      'company_id' : company_id}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
            #################### --- End Adjust Close --- #######################
        
        #Actualizo el tipo de cierre fiscal
        self.pool.get('account.fiscalyear').write(cr, uid, [old_fyear.id], {'fiscalyear_close_flag': '2'}, context=context)
        
        return True
    
    def realMethod(self, data, cr, uid, ids, context=None):
        '''
        Function realMethod: This function closes the accounts against themselves. 
                             Addition generates a movement in the period of the end of 
                             fiscal year closing and generates a movement in the opening 
                             period with previous reverse actions.

        @return: Returns true
                 type: bool
        '''
        obj_acc_period = self.pool.get('account.period')
        obj_acc_fiscalyear = self.pool.get('account.fiscalyear')
        obj_acc_journal = self.pool.get('account.journal')
        obj_acc_move = self.pool.get('account.move')
        obj_acc_move_line = self.pool.get('account.move.line')
        obj_acc_account = self.pool.get('account.account')
        obj_acc_journal_period = self.pool.get('account.journal.period')
        obj_acc_company = self.pool.get('res.company')
        obj_acc_account_preview = self.pool.get('df.account.fiscal.year.preview')
        currency_obj = self.pool.get('res.currency')

        if context is None:
            context = {}
        fy_id = data[0].fy_id.id

        cr.execute("SELECT id FROM account_period WHERE date_stop < (SELECT date_start FROM account_fiscalyear WHERE id = %s)", (str(data[0].fy2_id.id),))
        fy_period_set = ','.join(map(lambda id: str(id[0]), cr.fetchall()))
        cr.execute("SELECT id FROM account_period WHERE date_start > (SELECT date_stop FROM account_fiscalyear WHERE id = %s)", (str(fy_id),))
        fy2_period_set = ','.join(map(lambda id: str(id[0]), cr.fetchall()))

        if not fy_period_set or not fy2_period_set:
            raise osv.except_osv(_('UserError'), _('The periods to generate opening entries were not found'))

        period = obj_acc_period.browse(cr, uid, data[0].period_id.id, context=context)
        old_period = obj_acc_period.browse(cr, uid, data[0].fy3_id.id, context=context)
        new_fyear = obj_acc_fiscalyear.browse(cr, uid, data[0].fy2_id.id, context=context)
        old_fyear = obj_acc_fiscalyear.browse(cr, uid, fy_id, context=context)

        new_journal = data[0].journal_id.id
        new_journal = obj_acc_journal.browse(cr, uid, new_journal, context=context)
        company_id = new_journal.company_id.id
        company_obj = obj_acc_company.browse(cr, uid, company_id,
                                             context=context)

        if not new_journal.default_credit_account_id or not new_journal.default_debit_account_id:
            raise osv.except_osv(_('UserError'),
                    _('The journal must have default credit and debit account'))
        if (not new_journal.centralisation) or new_journal.entry_posted:
            raise osv.except_osv(_('UserError'),
                    _('The journal must have centralised counterpart without the Skipping draft state option checked!'))

        #delete existing move and move lines if any
        move_ids = obj_acc_move.search(cr, uid, [
            ('journal_id', '=', new_journal.id), ('period_id', '=', period.id)])
        if move_ids:
            move_line_ids = obj_acc_move_line.search(cr, uid, [('move_id', 'in', move_ids)])
            obj_acc_move_line._remove_move_reconcile(cr, uid, move_line_ids, context=context)
            obj_acc_move_line.unlink(cr, uid, move_line_ids, context=context)
            obj_acc_move.unlink(cr, uid, move_ids, context=context)

        cr.execute("SELECT id FROM account_fiscalyear WHERE date_stop < %s", (str(new_fyear.date_start),))
        result = cr.dictfetchall()
        fy_ids = ','.join([str(x['id']) for x in result])
        query_line = obj_acc_move_line._query_get(cr, uid,
                obj='account_move_line', context={'fiscalyear': fy_ids})
        
        #Actualizo el contexto para evitar la centralización del movimiento
        context.update({'is_not_centralise': True})
        
        #create the opening move
        vals = {
            'name': '/',
            'ref': '',
            'period_id': period.id,
            'date': period.date_start,
            'journal_id': new_journal.id,
            'narration': 'Asiento de Cierre Real'
        }
        move_id = obj_acc_move.create(cr, uid, vals, context=context)
        old_vals = {
            'name': '/',
            'ref': '',
            'period_id': old_period.id,
            'date': old_period.date_start,
            'journal_id': new_journal.id,
            'narration': 'Asiento de Cierre Real',
            'is_fiscalyear_close': True
        }
        old_move_id = obj_acc_move.create(cr, uid, old_vals, context=context)
        #################### --- Real Close --- #######################
        cr.execute('''
            SELECT a.id
            FROM account_account a
            LEFT JOIN account_account_type t ON (a.user_type = t.id)
            JOIN account_move_line aml ON (a.id = aml.account_id)
            WHERE a.active
            AND a.type != 'view'
            AND a.company_id = %s
            AND t.close_method = %s''', (company_id, 'creal', ))
        real_account = map(lambda x: x[0], cr.fetchall())
        
        for account in obj_acc_account.browse(cr, uid, real_account, context=context):
            #Verifico si la cuenta tiene una moneda
            if account.currency_id:
                if account.balance < 0:
                    #Convierto el balance a la moneda de la cuenta
                    #context.update({'date': rate_date})
                    currency_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                             account.currency_id.id, 
                                                                             account.balance,
                                                                             context=context)
                    move_line_vals = {'name' : "Cierre Real", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : 0,
                                      'debit' : (account.balance * -1), 
                                      'account_id' : account.id, 
                                      'period_id' : old_period.id, 
                                      'date' : old_period.date_start, 
                                      'move_id' : old_move_id, 
                                      'company_id' : company_id,
                                      'currency_id': account.currency_id.id,
                                      'amount_currency': (currency_account * -1)}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                    move_line_vals = {'name' : "Apertura", 
                                     'journal_id' : new_journal.id, 
                                     'credit' : (account.balance * -1),
                                     'debit' : 0, 
                                     'account_id' : account.id, 
                                     'period_id' : period.id, 
                                     'date' : period.date_start, 
                                     'move_id' : move_id, 
                                     'company_id' : company_id,
                                     'currency_id': account.currency_id.id,
                                     'amount_currency': (currency_account)}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                elif account.balance > 0:
                    #Convierto el debito-credito a la moneda de la cuenta
                    #context.update({'date': rate_date})
                    currency_account = self.pool.get('res.currency').compute(cr, uid, company_obj.currency_id.id,
                                                                             account.currency_id.id, 
                                                                             account.balance,
                                                                             context=context)
                    move_line_vals = {'name' : "Cierre Real", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : account.balance, 
                                      'debit' : 0, 
                                      'account_id' : account.id, 
                                      'period_id' : old_period.id, 
                                      'date' : old_period.date_start, 
                                      'move_id' : old_move_id, 
                                      'company_id' : company_id,
                                      'currency_id': account.currency_id.id,
                                      'amount_currency': (currency_account * -1)}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                    move_line_vals = {'name' : "Apertura", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : 0,
                                      'debit' : account.balance,
                                      'account_id' : account.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id, 
                                      'company_id' : company_id,
                                      'currency_id': account.currency_id.id,
                                      'amount_currency': (currency_account)}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
            else:
                if account.balance < 0:
                    move_line_vals = {'name' : "Cierre Real", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : 0,
                                      'debit' : ((account.balance)*-1), 
                                      'account_id' : account.id, 
                                      'period_id' : old_period.id, 
                                      'date' : old_period.date_start, 
                                      'move_id' : old_move_id, 
                                      'company_id' : company_id}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                    move_line_vals = {'name' : "Apertura", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : ((account.balance)*-1),
                                      'debit' : 0, 
                                      'account_id' : account.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id, 
                                      'company_id' : company_id}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                elif account.balance > 0:
                    move_line_vals = {'name' : "Cierre Real", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : account.balance ,
                                      'debit' : 0, 
                                      'account_id' : account.id, 
                                      'period_id' : old_period.id, 
                                      'date' : old_period.date_start, 
                                      'move_id' : old_move_id, 
                                      'company_id' : company_id}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
                    move_line_vals = {'name' : "Apertura", 
                                      'journal_id' : new_journal.id, 
                                      'credit' : 0,
                                      'debit' : account.balance , 
                                      'account_id' : account.id, 
                                      'period_id' : period.id, 
                                      'date' : period.date_start, 
                                      'move_id' : move_id, 
                                      'company_id' : company_id}
                    obj_acc_move_line.create(cr, uid, move_line_vals, context)
        
        #Actualizo el tipo de cierre fiscal
        self.pool.get('account.fiscalyear').write(cr, uid, [old_fyear.id], {'fiscalyear_close_flag': '3'}, context=context)
        
        return True
    
    def data_save(self, cr, uid, ids, context=None):
        '''
        Function data_save: This function close account fiscalyear 
                            and create entries in new fiscalyear
        @return: Returns a dict that contains the close of the wizard.
                type: dict
        '''
        def _reconcile_fy_closing(cr, uid, ids, context=None):
            '''
            Function _reconcile_fy_closing: This private function manually do the reconciliation on the 
                                            account_move_line given as `ids´, and directly through psql. 
                                            It's necessary to do it this way because the usual `reconcile()´ 
                                            function on account.move.line object is really resource greedy 
                                            (not supposed to work on reconciliation between thousands of records) 
                                            and it does a lot of different computation that are useless in 
`                                           this particular case.
            @return: Returns a dict that contains the id of the create account.move.reconcile.
                type: dict
            '''
            #check that the reconcilation concern journal entries from only one company
            cr.execute('select distinct(company_id) from account_move_line where id in %s',(tuple(ids),))
            if len(cr.fetchall()) > 1:
                raise osv.except_osv(_('Warning !'), _('The entries to reconcile should belong to the same company'))
            r_id = self.pool.get('account.move.reconcile').create(cr, uid, {'type': 'auto'})
            cr.execute('update account_move_line set reconcile_id = %s where id in %s',(r_id, tuple(ids),))
            return r_id
        data = self.browse(cr, uid, ids, context=context)
        if context is None:
            context = {}
        fy_id = data[0].fy_id.id
        old_fyear = self.pool.get('account.fiscalyear').browse(cr, uid, fy_id, context=context)
        if context.has_key('nature'):
            if context['nature']=='nominal':
                if not old_fyear.fiscalyear_close_flag:
                    self.nominalCloseComplete(data[0].fy_id.id, data[0].fy3_id.id, data[0].journal_id.id, cr, uid, ids, context)
                else:
                    raise osv.except_osv(_('UserError'),
                                         _('To "Generate Nominal Close", '
                                           'the Fiscal Year "% s" can not '
                                           'have any tax associated closure.\n'
                                           'Please check of operation.')% (old_fyear.name))
            elif context['nature']=='adjust':
                if old_fyear.fiscalyear_close_flag:
                    flag = int (old_fyear.fiscalyear_close_flag)
                    if flag >= 1 and flag < 3:
                        self.adjustMethod(data[0].fy_id.id, data[0].fy3_id.id, data[0].journal_id.id,  data[0].id, cr, uid, ids, context)
                    else:
                        if flag == 3:
                            raise osv.except_osv(_('UserError'),
                                             _('To "Generate Account Adjusts", '
                                               'the Fiscal Year "% s" can not '
                                               'have an associated process "Opening Entries".\n'
                                               'Please check of operation.')% (old_fyear.name))
                else:
                    raise osv.except_osv(_('UserError'),
                                         _('To "Generate Account Adjusts", '
                                           'the Fiscal Year "% s" '
                                           'must be associated with a process "Closing Nominal".\n'
                                           'Please check of operation.')% (old_fyear.name))
        else:
            if old_fyear.fiscalyear_close_flag:
                flag = int (old_fyear.fiscalyear_close_flag)
                if flag >= 1:
                    self.realMethod(data, cr, uid, ids, context)
                else:
                    raise osv.except_osv(_('UserError'),
                                         _('To "Generate Opening Entries", '
                                           'the Fiscal Year "% s" '
                                           'must be associated with a process "Closing Nominal".\n'
                                           'Please check of operation.')% (old_fyear.name))
            else:
                raise osv.except_osv(_('UserError'),
                                     _('To "Generate Opening Entries", '
                                       'the Fiscal Year "% s" '
                                       'must be associated with a process "Closing Nominal".\n'
                                       'Please check of operation.')% (old_fyear.name))
        return {'type': 'ir.actions.act_window_close'}

df_account_fiscalyear_close()
