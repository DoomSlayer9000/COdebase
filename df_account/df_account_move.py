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
from string import split
from lxml import etree
from operator import itemgetter
from string import join
import decimal_precision as dp


class df_account_move(osv.osv):
    """
    Class purpose:
        - Desoft solution to validate input accounting entries according to their\
          nature

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Move of OpenERP.

    Inherited model:
        - account.move

    Model Fields:
        - module: { type: (char), help: (Module) }
        
        - balance: { type: (float), help: (This is a field only used for internal purpose and shouldn't be displayed) }
        
        - create_uid: { type: (many2one), help: (User) }
        
        - wirte_uid: { type: (many2one), help: (User) }
        
        - narration: { type: (text), help: (Internal Note) }
        
        - journal_id: { type: (many2one), help: (Journal) }
        
        - reversed: { type: (boolean), help: (Reversed) }
        
        - period_state: { type: (function), help: (Period State) }
        
        - reversible: { type: (function), help: (Reversible) }
        
        - is_fiscalyear_close: { type: (boolean), help: (Is Fiscalyear Close) }

        - currency_id: { type: (many2one), help: (Currency) }

    Restrictions:
        - _check_journal_and_period_special: (This function check the journal and the period is special)

    Related Views:
        - df_account_view_move_form_inherit: {type : (form), inherit_id : (account.view_move_form), redefinition_type: (after, replace) }
        
        - df_view_account_move_calendar: {type : (calendar), inherit_id : (none), redefinition_type: (none) }
        
        - df_account_view_move_tree: {type : (tree), inherit_id : (account.view_move_tree), redefinition_type: (replace) }


    """
    _name = "account.move"
    _inherit = "account.move"
    _description = "Desoft account solution for Cuba companies"

    def _get_subsystem_installed(self, cr, uid, context=None):
        '''
        Function _get_subsystem_installed: Function that get a list of subsystem installed.
        @param obj_id: object id
        @return: Returns a dictionary that contains module installed.
                type: disc
        '''
        module_obj = self.pool.get('ir.module.module')
        list_module_id = module_obj.search(cr, uid, [
                                ('name', 'in', ('df_purchase', 'df_stock',
                                                'df_payroll', 'df_asset',
                                                'df_finance', 'df_sale')),
                                ('state', '=', 'installed')],
                                     context=context)
        list_module = []
        for idm in list_module_id:
            list_module.append(module_obj.browse(cr, uid, idm,
                                                 context=context).name)
        list_check = []
        for local in list_module:
            if local == 'df_finance':
                list_check.append("'cash'")
                list_check.append("'bank'")
            elif local == 'df_stock':
                list_check.append("'stock'")
            elif local == 'df_payroll':
                list_check.append("'payroll'")
            elif local == 'df_asset':
                list_check.append("'asset'")
                list_check.append("'asset_sale'")
                list_check.append("'asset_sale_refund'")
            elif local == 'df_sale':
                list_check.append("'sale'")
                list_check.append("'sale_refund'")
            elif local == 'df_purchase':
                list_check.append("'purchase'")
                list_check.append("'purchase_refund'")
        list_result = join(list_check, ',')
        return list_result
    
        
    def _period_state (self, cr, uid, ids, name, args, context=None):
        res = {}        
        for id in ids:
            if self.browse(cr, uid, id).period_id.state == "done":
                res[id] = 'done'
            else:
                res[id] = 'draft'
        return res
    
    def _reversible (self, cr, uid, ids, name, args, context=None):
        res = {}
        list_check = self._get_subsystem_installed(cr, uid, context)
        for id in ids:
            move_obj = self.browse(cr, uid, id)
            res[id] = False
            if move_obj.state == 'posted':
                if move_obj.reversed or move_obj.journal_id.type in list_check:
                    res[id] = False    
                else:
                    res[id] = True
        return res

    _columns = {
                'module': fields.char('Module', size=100),
                'balance': fields.float('Balance',
                                    digits_compute=dp.get_precision('Account'),
                help="This is a field only used for internal purpose and shouldn't be displayed"),
                'create_uid': fields.many2one('res.users', 'User', readonly=1),
                'write_uid': fields.many2one('res.users', 'User', readonly=1),
                'narration': fields.text('Internal Note', required=True),
                'journal_id': fields.many2one('account.journal', 'Journal',
                            required=True,
                            states={'posted': [('readonly', True)]}
                            ),
                'reversed': fields.boolean('Reversed'),
                'period_state': fields.function(_period_state, string='closed',
                                        type='char', size=64),
                'reversible': fields.function(_reversible, string='reversible',
                                        type='char', size=64),
                'is_fiscalyear_close': fields.boolean('Is Fiscalyear Close'),
                'currency_id': fields.many2one('res.currency',
                                                       'Currency'),
                }
    
    _defaults = {
        'reversed': False,
        'period_state': 'done',
        'reversible': False,
        'is_fiscalyear_close': False,
        'currency_id': lambda self, cr, uid, c: self.pool.\
                       get('res.users').browse(cr, uid, uid, c).company_id.currency_id.id
    }

    def _check_journal_and_period_special(self, cr, uid, ids, context=None):
        '''
        Function _check_journal_and_period_special: This function check the journal and 
                                                    the period is special
        @param ids: the journal to create or modify,
        @return: True or False if you can to save​​.
                 type: boolean
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        move_line = self.browse(cr, uid, ids[0])
        #Analizo si el journal asociado require analisis
        if move_line.journal_id.type == 'situation' and \
           not move_line.period_id.special:
            raise osv.except_osv(_('Warning !'), 
                                 _("Can not create the accounting entry!\n "
                                 "The selected journal needs to be "
                                 "restrained in an especial period.\nPlease "
                                 "check it before approve!"))
            return False
        elif move_line.journal_id.type != 'situation' and \
            move_line.period_id.special:
            raise osv.except_osv(_('Warning !'), 
                                 _("Can not create the accounting entry!\n "
                                 "The selected period needs to be restrained "
                                 "in a journal special.\nPlease "
                                 "check it before approve!"))
            return False
        return True

    _constraints = [
        (_check_journal_and_period_special,
         _('Can not create the accounting entry!\n Please check it before approve!'),
         ['journal_id'])
        ]

    def onchange_line_id(self, cr, uid, ids, line_ids, context=None):
        balance = 0.0
        for line in line_ids:
            if line[2]:
                if 'debit' in line[2]:
                    debit = line[2]['debit']
                else:
                    debit = 0.00
                if 'credit' in line[2]:
                    credit = line[2]['credit']
                else:
                    credit = 0.00
                balance += debit - credit
        return {'value': {'balance': balance}}

    def print_voucher(self, cr, uid, ids, context=None):
        '''
        Function print_voucher: To get the date and print the report
        @return : return report
        '''
        if context is None:
            context = {}
        data = {'ids': ids}
        res = self.read(cr, uid, ids, ['line_id', 'name', 'journal_id',
                                       'period_id', 'date', 'company_id',
                                       'ref', 'narration'], context=context)
        res = res and res[0] or {}
        data['form'] = res
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df_account_voucher_for_move',
            'datas': data,
       }        

    def revert(self, cr, uid, ids, context=None):

        dict = {}
        original_move = self.browse(cr, uid, ids)[0]
        dict.update({
                     'balance':original_move.balance,
                     'partner_id':original_move.partner_id.id,
                     'reversed': True,
                     'company_id': original_move.company_id.id,
                     'module': original_move.module,
                     'journal_id': original_move.journal_id.id,
                     'state': original_move.state,
                     'period_id': original_move.period_id.id,
                     'narration': _("It reverts the move: ") + original_move.name,
                     'date': original_move.date,
                     'amount': original_move.amount,
                     'ref': original_move.ref,
                     'to_check': original_move.to_check,
                     }) 
        new_move_id = self.create(cr, uid, dict, context)  
        new_move_obj = self.browse(cr, uid, new_move_id)
        obj_sequence = self.pool.get('ir.sequence')
        c = {'fiscalyear_id': new_move_obj.period_id.fiscalyear_id.id}
        journal = new_move_obj.journal_id
        new_name = obj_sequence.next_by_id(cr, uid, journal.sequence_id.id, c)  
        self.write(cr, uid, [new_move_id], {'name': new_name}, context=context)
                    
        originals_move_lines = original_move.line_id
        acc_move_line_model = self.pool.get('account.move.line')
        for orginal_move_line in originals_move_lines:
            db = {}
            db.update({
                      'debit':orginal_move_line.debit,
                      'credit':orginal_move_line.credit,
                      })            
            move_line = {}
            move_line.update({
                              'analytic_account_id': orginal_move_line.analytic_account_id.id,
                              'tax_code_id': orginal_move_line.tax_code_id.id,
                              'tax_amount': orginal_move_line.tax_amount,
                              'name': orginal_move_line.name,
                              'indicator_id': orginal_move_line.indicator_id.id,
                              'ref': orginal_move_line.ref,
                              'currency_id': orginal_move_line.currency_id.id,
                              'debit':db.get('credit', 0.0),
                              'credit':db.get('debit', 0.0),
                              'date_maturity': orginal_move_line.date_maturity,
                              'amount_currency': orginal_move_line.amount_currency,
                              'partner_id': orginal_move_line.partner_id.id,
                              'move_id': new_move_id,
                              'account_id': orginal_move_line.account_id.id,
                              })            
            new_move_line_id = acc_move_line_model.create(cr, uid, move_line, context)
        new_move_obj = self.browse(cr, uid, new_move_id)
        self.write(cr, uid, [original_move.id], {'reversed': True, 'narration': _("Reverted by move: ") + new_move_obj.name }, context=context)

    def create(self, cr, uid, vals, context=None):
        '''
        Function create: We override the create function in account.move model.

        @param vals: the current values for all fields to save,
        
        @return: Returns the function 'create' with the new values​​.
        '''
        if context is None:
            context = {}
        period_id = vals['period_id']
        date = vals['date']
        period_obj = self.pool.get('account.period').browse(cr, uid, period_id)
        result = {}

        if period_obj.special:

            fy_id = period_obj.fiscalyear_id.id
            periods_id = self.pool.get('account.period').normal_periods_opened(cr, uid,
                                                           period_obj.company_id.id, fy_id)
            if periods_id:
                raise osv.except_osv(_('Error'),
                    _('In order to create a move with an special period all other normal periods of the same fiscal year must be closed!'))

        if period_obj.date_start <= date and period_obj.date_stop >= date:
            result = super(df_account_move, self).create(cr, uid, vals,
                                                         context)
            return result
        else:
            raise osv.except_osv(_('Error'),
                    _('The selected date does not belong to selected period!'))

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                            context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating the 
                                  view for account.move model.
        @pararm view_id: Model View.
        @pararm view_type: Model Type View.
        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        if context is None:
            context = {}
        context['view_mode'] = True
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        res = super(df_account_move, self).fields_view_get(cr, uid,
        view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        if view_type in ['form']:
            if user.company_id.has_account_move_all_control:
                list_check = self._get_subsystem_installed(cr, uid, context)
                domain = "[('type','not in',[" + list_check + "])]"
                doc = etree.XML(res['arch'])
                node = doc.xpath("//field[@name='journal_id']")[0]
                node.set('domain', domain)
                res['arch'] = etree.tostring(doc)
            else:
                doc = etree.XML(res['arch'])
                node = doc.xpath("//field[@name='journal_id']")[0]
                res['arch'] = etree.tostring(doc)
        return res

    def get_subsystem_name(self, journal_type):
        '''
        Function get_subsystem_name: Function that get a str of subsystem name installed.
        @param obj_id: object id
        @return: Returns a str that contains module installed.
                type: str
        '''
        if journal_type == "stock":
            return "Stock"
        elif journal_type == "asset":
            return "Asset"
        elif journal_type == "bank":
            return "Bank"
        elif journal_type == "cash":
            return "Cash"
        elif journal_type == "payroll":
            return "Payroll"
        elif journal_type == "sale" or journal_type == "sale_refund":
            return "Sale"
        elif journal_type == "purchase" or journal_type == "purchase_refund":
            return "Purchase"
        elif journal_type == "asset_sale" or journal_type == "asset_sale_refund":
            return "Asset Sale"
        else:
            return journal_type

    def unlink(self, cr, uid, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              node account move'.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids:  List of account move IDs,
        @return: Returns to delete node.
        '''
        if not context:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        flag_error=False
        errors=[]
        if user.company_id.has_account_move_all_control:
            if context.get('delete', False):
                for id in ids:
                    if self.browse(cr, uid, id).journal_id.type!=context.get('delete') and \
                       not self.browse(cr, uid, id).journal_id.type.endswith('_refund'):
                        flag_error=True
                        errors.append(self.browse(cr, uid, id).name)            
                if flag_error:
                    text_errors=', '.join(errors)                
                    raise osv.except_osv(_('Invalid action !'), _('You can not '
                                                                  'delete the following account move: "%s" because '
                                                                  'it belongs to others subsystems.') % (text_errors))
            else:                                     
                list_check = self._get_subsystem_installed(cr, uid, context)            
                for id in ids:
                    if (self.browse(cr, uid, id).journal_id.type not in list_check and len(list_check) != 0):
                        if not self.browse(cr, uid, id).journal_id.type in ['situation', 'general']:
                            raise osv.except_osv(_('Invalid action !'), _('You can not '
                                                                          'delete the following account move: "%s" because '
                                                                          'it belongs to subsystem: "%s".') % ((self.browse(cr, uid, id).name),
                                                                 (_(self.get_subsystem_name(self.browse(cr, uid, id).journal_id.type)))))
            for id in ids:
                if self.browse(cr, uid, id).is_fiscalyear_close:
                    fiscalyear_obj = self.browse(cr, uid, id).period_id.fiscalyear_id
                    
                    if fiscalyear_obj.fiscalyear_close_flag:
                        temp = int(fiscalyear_obj.fiscalyear_close_flag)
                        if temp == 1:
                            self.pool.get('account.fiscalyear').write(cr, uid, [fiscalyear_obj.id], {'fiscalyear_close_flag': None}, context=context)
                        else:
                            self.pool.get('account.fiscalyear').write(cr, uid, [fiscalyear_obj.id], {'fiscalyear_close_flag': str(temp - 1)}, context=context)
            
            return super(df_account_move, self).unlink(cr, uid, ids, context)
        else:
            for id in ids:
                if self.browse(cr, uid, id).is_fiscalyear_close:
                    fiscalyear_obj = self.browse(cr, uid, id).period_id.fiscalyear_id
                    
                    if int(fiscalyear_obj.fiscalyear_close_flag) > 0:
                        temp = int(fiscalyear_obj.fiscalyear_close_flag)
                        if temp == 1:
                            self.pool.get('account.fiscalyear').write(cr, uid, [fiscalyear_obj.id], {'fiscalyear_close_flag': None}, context=context)
                        else:
                            self.pool.get('account.fiscalyear').write(cr, uid, [fiscalyear_obj.id], {'fiscalyear_close_flag': str(temp - 1)}, context=context)
            
            return super(df_account_move, self).unlink(cr, uid, ids, context)
    
    def write(self, cr, uid, ids, vals, context=None):
        '''
        Function write: We override the write function in account.move model.

        @param vals: the current values for all fields to write,
        
        @return: Returns the function 'write' with the new values​​.
        '''
        if not context:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        flag_error=False
        errors=[]
        
        if context.get('module', False) and context.get('module')=='df_account':
            return super(df_account_move, self).write(cr, uid, ids, vals, context=context)
        
        if user.company_id.has_account_move_all_control:
            if context.get('write', False):
                for id in ids:
                    if self.browse(cr, uid, id).journal_id.type!=context.get('write') and \
                       not self.browse(cr, uid, id).journal_id.type.endswith('_refund'):
                        flag_error=True
                        errors.append(self.browse(cr, uid, id).name)            
                if flag_error:
                    text_errors=', '.join(errors)                
                    raise osv.except_osv(_('Invalid action !'), _('You can not '
                                                                  'update the following account move: "%s" because '
                                                                  'it belongs to others subsystems.') % (text_errors))
            else:                                     
                list_check = self._get_subsystem_installed(cr, uid, context)            
                for id in ids:
                    if self.browse(cr, uid, id).journal_id.type not in list_check and len(list_check) != 0:
                        if not self.browse(cr, uid, id).journal_id.type in ['situation', 'general']:
                            raise osv.except_osv(_('Invalid action !'), _('You can not '
                                                                          'update the following account move: "%s" because '
                                                                          'it belongs to subsystem: "%s".') % ((self.browse(cr, uid, id).name),
                                                                 (_(self.get_subsystem_name(self.browse(cr, uid, id).journal_id.type)))))
            return super(df_account_move, self).write(cr, uid, ids, vals, context=context)
        else:
            return super(df_account_move, self).write(cr, uid, ids, vals, context=context)
    
    def post(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        invoice = context.get('invoice', False)
        valid_moves = self.validate(cr, uid, ids, context)

        if not valid_moves:
            raise osv.except_osv(_('Integrity Error !'), _('You can not validate a non-balanced entry !\nMake sure you have configured payment terms properly !\nThe latest payment term line should be of the type "Balance" !'))
        obj_sequence = self.pool.get('ir.sequence')
        for move in self.browse(cr, uid, valid_moves, context=context):
            if move.name =='/':
                new_name = False
                journal = move.journal_id

                if invoice and invoice.internal_number:
                    new_name = invoice.internal_number
                else:
                    if journal.sequence_id:
                        c = {'fiscalyear_id': move.period_id.fiscalyear_id.id}
                        new_name = obj_sequence.next_by_id(cr, uid, journal.sequence_id.id, c)
                    else:
                        raise osv.except_osv(_('Error'), _('No sequence defined on the journal !'))

                if new_name:
                    self.write(cr, uid, [move.id], {'name':new_name}, context)

        cr.execute('UPDATE account_move '\
                   'SET state=%s '\
                   'WHERE id IN %s',
                   ('posted', tuple(valid_moves),))
        return True

    def button_validate(self, cursor, user, ids, context=None):
        '''
        Function button_validate: Redeploying the function 'button_validate'.
        
        @param ids:  List of account move IDs,
        
        @return: Returns the function 'post'.
        '''
        #Primero chequeo la validacion en el journal si es que la lleva con 
        #respecto a la naturaleza
        self._check_move_nature_in_post(cursor, user, ids, context)
        #Luego chequeo la validacion en el journal si es que la lleva con respecto 
        #a la naturaleza de las cuentas analíticas
        self._check_require_analysis_journal_move_line_analytic_account_in_post(cursor,
                                                                                user,
                                                                                ids,context)
        for move in self.browse(cursor, user, ids, context=context):
            # check that all accounts have the same topmost ancestor
            top_common = None
            for line in move.line_id:
                account = line.account_id
                top_account = account
                while top_account.parent_id:
                    top_account = top_account.parent_id
                if not top_common:
                    top_common = top_account
                elif top_account.id != top_common.id:
                    raise osv.except_osv(_('Error !'),
                                         _('You cannot validate this journal entry because account "%s" does not belong to chart of accounts "%s"!') % (account.name, top_common.name))
        return self.post(cursor, user, ids, context=context)

    def _check_move_nature_in_post(self, cr, uid, ids, context=None):
        '''
        Function _check_move_nature: Redeploying the function '_check_move_nature'\
                                     in account_move_line
        
        @param ids:  List of account move IDs,
        
        @return: True or False if you can to save​​.
                 type: boolean
        '''
        if not context:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        move_obj = self.browse(cr, uid, ids, context=context)[0]
        if move_obj.journal_id.require_analysis and \
           move_obj.journal_id.post_analysis:
            for move_line in move_obj.line_id:
                first_check = True
                second_check = True

                ids_acc = move_line.account_id.id
                nature = self.pool.get('account.account').browse(cr, uid, ids_acc,
                                                             context=context).nature
                if nature == 'debitor':
                    cr.execute('SELECT (sum(debit)) as tot_debit \
                                FROM account_move_line l \
                                WHERE l.account_id = %s', (ids_acc,))
                    sum_debit = cr.fetchone()[0] or 0.0

                    cr.execute('SELECT (sum(credit)) as tot_credit \
                                FROM account_move_line l \
                                WHERE l.account_id = %s', (ids_acc,))
                    sum_credit = cr.fetchone()[0] or 0.0
                    if sum_debit < sum_credit:
                        first_check = False
                else:
                    if nature == 'creditor':
                        cr.execute('SELECT (sum(debit)) as tot_debit \
                                    FROM account_move_line l \
                                    WHERE l.account_id = %s', (ids_acc,))
                        sum_debit = cr.fetchone()[0] or 0.0

                        cr.execute('SELECT (sum(credit)) as tot_credit \
                                    FROM account_move_line l \
                                    WHERE l.account_id = %s', (ids_acc,))
                        sum_credit = cr.fetchone()[0] or 0.0
                        if sum_credit < sum_debit:
                            first_check = False

                second_check = self.pool.get('account.move.line')._check_1st_level_account_nature(cr, uid, ids_acc,
                                                                                                  context=context)
                if not(first_check and second_check):
                    message = _("Can not post the accounting entry!\n The operation to "
                                "carry out goes against the nature of the account."
                                "The account is: ")
                    var = ' / '.join([self.pool.get('account.account').browse(cr, uid, ids_acc,
                                                                              context=context).code, 
                                      self.pool.get('account.account').browse(cr, uid, ids_acc,
                                                                              context=context).name])

                    message += var + ' '
                    message += _("please check of operation.")
                    raise osv.except_osv(_('Invalid action !'), 
                                     message)
                    return False
        return True

    def _check_require_analysis_journal_move_line_analytic_account_in_post(self,
                                                                           cr, uid, 
                                                                           ids, 
                                                                           context=None):
        '''
        Function _check_require_analysis_journal_move_line_analytic_account_in_post: This function check type account 
                                                                                     require analysis in post
        
        @param ids: the journal to create or modify,
        
        @return: True or False if you can to save​​.
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        move_obj = self.browse(cr, uid, ids[0])
        #Analizo si el journal asociado require analisis
        if move_obj.journal_id.require_analysis and \
           move_obj.journal_id.post_analysis:
            for move_line in move_obj.line_id:
                analysis_analytic_account_list = move_line.journal_id.analysis_analytic_account
                if len(analysis_analytic_account_list)!= 0 and move_line.analytic_account_id:
                    for analysis_elements in analysis_analytic_account_list:
                        #Analiso por la cuenta analitica y los elementos requeridos para el
                        if move_line.analytic_account_id.id == analysis_elements.analytic_account_id.id:
                            #Primero Busco los totales de los Debitos y Creditos donde se encuentra la Cuenta Analítica
                            sum_debit = self.pool.get('account.move.line').get_sum_debit_account_periodo_analytic_account (cr,
                                                                                                                           move_line.period_id.id,
                                                                                                                           move_line.analytic_account_id.id)
                            sum_credit = self.pool.get('account.move.line').get_sum_credit_account_periodo_analytic_account (cr,
                                                                                                                             move_line.period_id.id,
                                                                                                                             move_line.analytic_account_id.id)
                            #Luego lo Analizo de Acuerdo con la Naturales
                            if analysis_elements.nature == 'creditor':
                                if sum_credit < sum_debit:
                                    raise osv.except_osv(_('Warning !'),
                                                         _('Can not post the accounting entry!\n The operation to '
                                                           'carry out goes against the nature of the analytic account: "%s", defined in the journal.\n'
                                                           'Please check of operation.') % move_line.analytic_account_id.name)
                                    return False
                            elif analysis_elements.nature == 'debitor':
                                if sum_debit < sum_credit:
                                    raise osv.except_osv(_('Warning !'),
                                                         _('Can not post the accounting entry!\n The operation to '
                                                           'carry out goes against the nature of the analytic account: "%s", defined in the journal.\n'
                                                           'Please check of operation.') % move_line.analytic_account_id.name)
                                    return False
                            else:
                                return True
        return True

    #
    # Validate a balanced move. If it is a centralised journal, create a move.
    #
    def validate(self, cr, uid, ids, context=None):
        if context and ('__last_update' in context):
            del context['__last_update']

        valid_moves = [] #Maintains a list of moves which can be responsible to create analytic entries
        obj_analytic_line = self.pool.get('account.analytic.line')
        obj_move_line = self.pool.get('account.move.line')
        for move in self.browse(cr, uid, ids, context):
            # Unlink old analytic lines on move_lines
            for obj_line in move.line_id:
                for obj in obj_line.analytic_lines:
                    obj_analytic_line.unlink(cr,uid,obj.id)

            journal = move.journal_id
            amount = 0
            line_ids = []
            line_draft_ids = []
            company_id = None
            for line in move.line_id:
                amount += line.debit - line.credit
                line_ids.append(line.id)
                if line.state=='draft':
                    line_draft_ids.append(line.id)

                if not company_id:
                    company_id = line.account_id.company_id.id
                if not company_id == line.account_id.company_id.id:
                    raise osv.except_osv(_('Error'), _("Couldn't create move between different companies"))

                if line.account_id.currency_id and line.currency_id:
                    if line.account_id.currency_id.id != line.currency_id.id and (line.account_id.currency_id.id != line.account_id.company_id.currency_id.id):
                        raise osv.except_osv(_('Error'), _("""Couldn't create move with currency different from the secondary currency of the account "%s - %s". Clear the secondary currency field of the account definition if you want to accept all currencies.""") % (line.account_id.code, line.account_id.name))

            if abs(amount) < 10 ** -4:
                # If the move is balanced
                # Add to the list of valid moves
                # (analytic lines will be created later for valid moves)
                valid_moves.append(move)

                # Check whether the move lines are confirmed

                if not line_draft_ids:
                    continue
                # Update the move lines (set them as valid)

                obj_move_line.write(cr, uid, line_draft_ids, {
                    'state': 'valid'
                }, context, check=False)

                account = {}
                account2 = {}

                if journal.type in ('purchase','sale'):
                    for line in move.line_id:
                        code = amount = 0
                        key = (line.account_id.id, line.tax_code_id.id)
                        if key in account2:
                            code = account2[key][0]
                            amount = account2[key][1] * (line.debit + line.credit)
                        elif line.account_id.id in account:
                            code = account[line.account_id.id][0]
                            amount = account[line.account_id.id][1] * (line.debit + line.credit)
                        if (code or amount) and not (line.tax_code_id or line.tax_amount):
                            obj_move_line.write(cr, uid, [line.id], {
                                'tax_code_id': code,
                                'tax_amount': amount
                            }, context, check=False)
            elif journal.centralisation:
                # If the move is not balanced, it must be centralised...

                # Add to the list of valid moves
                # (analytic lines will be created later for valid moves)
                valid_moves.append(move)

                #
                # Update the move lines (set them as valid)
                #
                if not context.has_key('is_not_centralise'):
                    self._centralise(cr, uid, move, 'debit', context=context)
                    self._centralise(cr, uid, move, 'credit', context=context)
                obj_move_line.write(cr, uid, line_draft_ids, {
                    'state': 'valid'
                }, context, check=False)
            else:
                # We can't validate it (it's unbalanced)
                # Setting the lines as draft
                obj_move_line.write(cr, uid, line_ids, {
                    'state': 'draft'
                }, context, check=False)
        # Create analytic lines for the valid moves
        for record in valid_moves:
            obj_move_line.create_analytic_lines(cr, uid, [line.id for line in record.line_id], context)

        valid_moves = [move.id for move in valid_moves]
        return len(valid_moves) > 0 and valid_moves or False

df_account_move()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
