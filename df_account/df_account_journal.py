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


from osv import osv
from osv import fields
from tools.translate import _
import decimal_precision as dp
from openerp.osv.fields import one2many


class df_account_journal(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Journal.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Journal of OpenERP.

    Inherited model:
        - account.journal

    Model Fields:
        - name: { type: (char), help: (Journal Name) }

        - type: { type: (selection), help: (Journal Type:
                                           - Select 'Sale' for customer invoices journals.
                                           - Select 'Purchase' for supplier invoices journals.
                                           - Select 'Cash' or 'Bank' for journals that are used in customer
                                             or supplier payments.
                                           - Select 'General' for miscellaneous operations journals.
                                           - Select 'Opening/Closing Situation' for entries generated for
                                             new fiscal years.
                                           - Select 'Payroll' for Payroll operations journals.
                                           - Select 'Fixed Asset' for asset operations journals.
                                           - Select 'Stock' for stock operations journals.) }

        - require_analysis: { type: (boolean), help: (Activate 'Require Analysis' to
                                                      execute the restrictions in movements in his
                                                      lines or of accounting transactions in dependence
                                                      of the established configuration.) }

        - post_analysis: { type: (boolean), help: (Activate 'Post Analysis' to enable
                                                  the restrictions when an accounting entry settle down in dependence
                                                  of the established configuration.) }

        - analysis: { type: (one2many), help: (Create the restrictions through the types of beadings which are:
                                               1- Select 'Require Indicator' if the entry require the 'Indicator' field.
                                               2- Select 'Require Analytic Account' if the entry require the 'Analytic Account' field.
                                               3- Select 'Require Partner' if the entry require the 'Partner' field.) }

        - black_list: { type: (text), help: (List Analysis.) }

        - analysis_analytic_account: { type: (one2many), help: (Create the restrictions through the Analytic Account beadings 
                                                                in which his nature is  defined:
                                                                Creditor: Represents the credit obtained by the entity sales of 
                                                                          their products or services.
                                                                Debitor: Represents the debit incurred by the entity in the course 
                                                                         of its business.
                                                                Mixed: In certain periods or operations may behave in different ways 
                                                                         depending on their balance.) }

        - black_list_analytic_account: { type: (text), help: (List Analysis.) }

    Restrictions:
        - _check_currency_account_res_parnter_bank: (Can not create the journal
                                                     account because the currency are incompatible)

        - _check_analysis_lines: (You must select one or more Analysis Line for this Journal)

        - _check_default_credit_account_id_default_debit_account_id_bank: (Can not create the journal 
                                                                           because credit or debit account 
                                                                           are exists for Bank and Cheques type)

    Related Views:
        - df_view_account_journal_form_inherit: {type : (form), inherit_id : (account.view_account_journal_form), redefinition_type: (after, replace) }

    """
    _name = "account.journal"
    _inherit = "account.journal"
    _description = "Desoft solution for check to validate the currency of the\
     journal and account  bank. format solution for Cuba companies"

    _columns = {
        'name': fields.char('Journal Name', size=64, translate=True,
                            required=True),
        'type': fields.selection([('sale', 'Sale'),
                                  ('sale_refund', 'Sale Refund'),
                                  ('purchase', 'Purchase'),
                                  ('purchase_refund', 'Purchase Refund'),
                                  ('cash', 'Cash'),
                                  ('bank', 'Bank and Cheques'),
                                  ('general', 'General'),
                                  ('situation', 'Opening/Closing Situation'),
                                  ('payroll', 'Payroll'),
                                  ('asset', 'Fixed Asset'),
                                  ('stock', 'Stock'),
                                  ('asset_sale', 'Asset Sale'),
                                  ('asset_sale_refund', 'Asset Sale Refund'),],
                                 'Type', size=32, required=True,
             help="Select 'Sale' for customer invoices journals."\
             " Select 'Purchase' for supplier invoices journals."\
             " Select 'Cash' or 'Bank' for journals that are used in customer"\
             " or supplier payments."\
             " Select 'General' for miscellaneous operations journals."\
             " Select 'Opening/Closing Situation' for entries generated for"\
             " new fiscal years."\
             " Select 'Payroll' for Payroll operations journals."\
             " Select 'Fixed Asset' for asset operations journals."\
             " Select 'Stock' for stock operations journals."),
        'require_analysis': fields.boolean('Enabling Restrictions',
                                           help="Activate 'Enabling Restrictions' to "\
                                           "execute the restrictions in movements in his "\
                                           "lines or of accounting transactions in dependence "\
                                           "of the established configuration."),
        'post_analysis': fields.boolean('Enabling Post Restrictions',
                                           help="Activate 'Enabling Post Restrictions' to enable "\
                                           "the restrictions when an accounting entry settle down in dependence "\
                                           "of the established configuration."),
        'analysis': fields.one2many('account.journal.analysis', 'journal_id', 'Require Account Analysis',
                                    help="Create the restrictions through the types of beadings which are: \n"\
                                    "1- Select 'Require Indicator' if the entry require the 'Indicator' field.\n"\
                                    "2- Select 'Require Analytic Account' if the entry require the 'Analytic Account' field.\n"\
                                    "3- Select 'Require Partner' if the entry require the 'Partner' field."),
        'black_list': fields.text("List Analysis", required=False,
                                  invisible=True),
        'analysis_analytic_account': fields.one2many('account.journal.analysis.analytic.account', 'journal_id', 'Require Analytic Account Analysis',
                                                     help="Create the restrictions through the Analytic Account beadings in which his nature is  defined:\n"\
                                                     "Creditor: Represents the credit obtained by the entity sales of their products or services.\n"\
                                                     "Debitor: Represents the debit incurred by the entity in the course of its business.\n"\
                                                     "Mixed: In certain periods or operations may behave in different ways depending on their balance."),
        'black_list_analytic_account': fields.text("List Analysis", required=False,
                                                   invisible=True),
    }

    def _check_currency_account_res_parnter_bank(self, cr, uid, ids,
                                                 context=None):
        '''
        Function _check_currency_account_res_parnter_bank: This function check to validate the 
                                                           currency of the journal and
        account bank.
        
        @return: True or False if you can to save​​.
                type: boolean.
        '''
        obj_journal = self.browse(cr, uid, ids, context=context)[0]
        if obj_journal.type == 'bank':
            ids_bank_account = self.pool.get('res.partner.bank').search(cr,
                        uid, [('journal_id', 'in', [ids])], context=context)
            if ids_bank_account:
                for obj_bank_acc in self.pool.get('res.partner.bank').browse(
                                 cr, uid, ids_bank_account, context=context):
                    if not obj_journal.currency.id:
                        return True
                    if obj_journal.currency.id != obj_bank_acc.currency.id:
                        return False
        return True

    def _check_default_credit_account_id_default_debit_account_id_bank(self,
                                                cr, uid, ids, context=None):
        '''
        Function _check_default_credit_account_id_default_debit_account_id_bank: This function check default 
                                                                                 credit account and default 
                                                                                 debit account in account bank.

        @return: True or False if you can to save​​.
                type: boolean.
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        obj_journal = self.browse(cr, uid, ids, context=context)[0]
        if obj_journal.type == 'bank':
            if (obj_journal.default_credit_account_id and
                obj_journal.default_debit_account_id):
                account_journal = self.pool.get('account.journal')
                ids_bank_credit = account_journal.search(cr, uid,
                [('default_credit_account_id', '=',
                obj_journal.default_credit_account_id.id)])
                ids_bank_debit = account_journal.search(cr, uid,
                [('default_debit_account_id', '=',
                obj_journal.default_debit_account_id.id)])

                if len(ids_bank_credit) > 1:
                    list_id = []
                    list_id.append(obj_journal.default_credit_account_id.id)
                    account_obj = self.pool.get('account.account').browse(cr,
                    uid, list_id, context=context)
                    raise osv.except_osv(_('Warning !'),
                    _("Error! Can not create the journal because the account")
                    + " " + account_obj[0].code + "-" + account_obj[0].name
                    + " " + _("exists for the Bank and Cheques type."))
                    return False

                if len(ids_bank_debit) > 1:
                    list_id = []
                    list_id.append(obj_journal.default_debit_account_id.id)
                    account_obj = self.pool.get('account.account').browse(cr,
                    uid, list_id, context=context)
                    raise osv.except_osv(_('Warning !'),
                    _("Error! Can not create the journal because the account")
                    + " " + account_obj[0].code + "-" + account_obj[0].name
                    + " " + _("exists for the Bank and Cheques type."))
                    return False
        return True
    
    def _check_analysis_lines(self, cr, uid, ids, context=None):
        '''
        Function _check_analysis_lines: This function check analysis lines 
                                        in the journal.

        @return: True or False if you can to save​​.
                type: boolean.
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        obj_journal = self.browse(cr, uid, ids, context=context)[0]
            
        if obj_journal.require_analysis:            
            if len(obj_journal.analysis)!=0:
                analysis= obj_journal.analysis
                type_list = []
                for a in analysis:
                    if a.internal_type.code in type_list:
                        raise osv.except_osv(_('Error'), _('There are more than one Analysis Line with the same Internal Type Account'))
                        return False
                    else:
                        type_list.append(a.internal_type.code)   
                return True                 
            else:
                raise osv.except_osv(_('Error'),
                    _('You must select one or more Analysis Line for this Journal'))   
                return False         
        return True
    
    def write(self, cr, uid, ids, vals, context=None):
        '''
        Function write: Redeploying the function 'write' to save \
                        the journal.

        @param vals: the current values for all fields to write,
        
        @return: Returns the function 'write' with the values​​.
        '''
        if not context:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        type_out = vals.get('type', False)
        if type_out:
            account_move_ids = self.pool.get('account.move').search(cr, uid,[('journal_id', '=',ids[0])])
            if len(account_move_ids) > 0:
                list_move_name = self.get_move_name (cr, uid, account_move_ids)
                move_name_str = ','.join(list_move_name)
                if len(list_move_name) > 1:
                    raise osv.except_osv(_('Error'), _("Can not modified the journal!\n "
                                                       "The journal finds associated accounting entries: %s.\n") % (move_name_str))
                    return False
                else:
                    if len(list_move_name) == 1:
                        raise osv.except_osv(_('Error'), _("Can not modified the journal!\n "
                                                       "The journal finds associated the accounting entry: %s.\n") % (move_name_str))
                        return False
                    else:
                        raise osv.except_osv(_('Error'), _("Can not modified the journal!\n "
                                                           "The journal finds associated with accounting entries without post.\n"))
                        return False
        return super(df_account_journal, self).write(cr, uid, ids, vals, context=context)

    def get_move_name (self, cr, uid, account_move_ids):
        '''
        Function get_move_name: This method is used to obtain the account move list.

        @param account_move_ids: account move list ids,
        
        @return: Returns a list that contains a list of account move.
                 type: list
        '''
        list_name = []
        for move in self.pool.get('account.move').browse(cr, uid, 
                                                         account_move_ids):
            if move.name != '/':
                list_name.append(move.name)
        return list_name

    _constraints = [
        (_check_currency_account_res_parnter_bank, 'Can not create the journal\
                             account because the currency are incompatible',
        ['currency']),
        (_check_analysis_lines, 'You must select one or more Analysis Line for this Journal',
        ['require_analysis']),
        (_check_default_credit_account_id_default_debit_account_id_bank,
         'Can not create the journal because credit or debit account are\
         exists for Bank and Cheques type.',
        ['default_credit_account_id', 'default_debit_account_id']),
    ]

    def onchange_type(self, cr, uid, ids, type, currency, context=None):
        '''
        Function onchange_type: This function that controls the internal type
                                change to create journal.

        @param type: internal type entered by the user,
        
        @param currency: currency id entered by the user,
        
        @return: Returns a dict that contains definition for domain field.
                 type: dict
        '''
        obj_data = self.pool.get('ir.model.data')
        user_pool = self.pool.get('res.users')

        type_map = {
            'sale': 'account_sp_journal_view',
            'sale_refund': 'account_sp_refund_journal_view',
            'purchase': 'account_sp_journal_view',
            'purchase_refund': 'account_sp_refund_journal_view',
            'cash': 'account_journal_bank_view',
            'bank': 'account_journal_bank_view',
            'general': 'account_journal_view',
            'situation': 'account_journal_view'
        }

        res = {}
        view_id = type_map.get(type, 'account_journal_view')
        user = user_pool.browse(cr, uid, uid)
        if type in ('cash', 'bank') and currency and \
            user.company_id.currency_id.id != currency:
            view_id = 'account_journal_bank_view_multi'
        data_id = obj_data.search(cr, uid,
                [('model', '=', 'account.journal.view'),
                 ('name', '=', view_id)])
        data = obj_data.browse(cr, uid, data_id[0], context=context)

        res.update({
            'centralisation': type == 'situation',
            'view_id': data.res_id,
        })
        if type == 'situation':
            domain = {'default_credit_account_id': [('type', '!=', 'view'),
                                                    ('type', '=', 'result')],
                      'default_debit_account_id': [('type', '!=', 'view'),
                                                   ('type', '=', 'result')]}
        else:
            domain = {'default_credit_account_id': [('type', '!=', 'view')],
                      'default_debit_account_id': [('type', '!=', 'view')]}
        return {
            'value': res,
            'domain': domain
        }

    def onchange_analysis(self, cr, uid, ids, analysis,
                                 context=None):
        '''
        Function onchange_analysis: This function that controls the analysis
                                    change to create journal.

        @param analysis: analysis journal,
        
        @return: Returns a dict that contains definition of the analysis journal list.
                 type: dict
        '''
        res = {'value': {}}
        list_internal_type = {}
        if context is None:
            context = {}
        if  analysis:
            #Validar que no se cambiaron los tipos de cuentas
            for x in analysis:
                list_id = []
                if not x[2]:#Si es falso es porque lla esta creado
                    journal_analysis = self.pool.get('account.journal.analysis').browse(cr,uid, [x[1]], context=context)
                    list_id.append(journal_analysis[0].internal_type.id)
                else:
                    dics = x[2]
                    if dics.has_key('internal_type'):
                        list_id.append(x[2]['internal_type'])
                    else:
                        #Ya esta creado pero no edito el internal_type
                        journal_analysis = self.pool.get('account.journal.analysis').browse(cr,uid, [x[1]], context=context)
                        list_id.append(journal_analysis[0].internal_type.id)
                internal_type = self.pool.get('journal.analysis.type.internal').browse(cr,uid, list_id, context=context)
                if len(internal_type) > 0:
                    list_internal_type[internal_type[0].code] = True
            black_list = list_internal_type.keys()
            res['value']['black_list'] = black_list
        return res

    def onchange_analysis_analytic_account(self, cr, uid, ids, 
                                           analysis_analytic_account,
                                           context=None):
        '''
        Function onchange_analysis_analytic_account: This function that controls the analysis analytic
                                                     change to create journal.

        @param analysis_analytic_account: analysis analytic journal,
        
        @return: Returns a dict that contains definition of the analysis analytic journal list.
                 type: dict
        '''
        res = {'value': {}}
        list_analytic_account = {}
        if context is None:
            context = {}
        if  analysis_analytic_account:
            for x in analysis_analytic_account:
                list_id = []
                if not x[2]:#Si es falso es porque lla esta creado
                    journal_analysis = self.pool.get('account.journal.analysis.analytic.account').browse(cr,uid, [x[1]], context=context)
                    list_id.append(journal_analysis[0].analytic_account_id.id)
                else:
                    dics = x[2]
                    if dics.has_key('analytic_account_id'):
                        list_id.append(x[2]['analytic_account_id'])
                    else:
                        #Ya esta creado pero no edito el analytic_account_id
                        journal_analysis = self.pool.get('account.journal.analysis.analytic.account').browse(cr,uid, [x[1]], context=context)
                        list_id.append(journal_analysis[0].analytic_account_id.id)
                if len(list_id) > 0:
                    list_analytic_account[list_id[0]] = True
            black_list = list_analytic_account.keys()
            res['value']['black_list_analytic_account'] = black_list
        return res

df_account_journal()


class df_account_analytic_journal(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Analytic Journal.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Analytic Journal of OpenERP.

    Inherited model:
        - account.analytic.journal

    Model Fields:
        - name: { type: (char), help: (Journal Name) }

        - code: { type: (char), help: (Journal Code) }

        - company_id: { type: (many2one), help: (Company) }

    Restrictions:
        - code_company_uniq: (The code of the journal must be unique per company)

        - name_company_uniq: (The name of the journal must be unique per company)

    Related Views: none
    """
    _name = 'account.analytic.journal'
    _inherit = "account.analytic.journal"
    _description = "Desoft solution for check to validate the code of the\
     journal."

    _columns = {
        'name': fields.char('Journal Name', size=64, required=True,
                            translate=True),
        'code': fields.char('Journal Code', size=8, required=True),
        'company_id': fields.many2one('res.company', 'Company', required=True),
    }

    _sql_constraints = [
        ('code_company_uniq', 'unique (code, company_id)',
         'The code of the journal must be unique per company !'),
        ('name_company_uniq', 'unique (name, company_id)',
         'The name of the journal must be unique per company !'),
    ]

df_account_analytic_journal()


class account_journal_view(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Journal View.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Journal View of OpenERP.

    Inherited model:
        - account.journal.view

    Model Fields:
        - name: { type: (char), help: (Journal View Name) }

        - columns_id: { type: (char), help: (Columns of the Journal View) }

    Restrictions:
        - _check_column: (Function that controls if the columns of the journal view is empty)

    Related Views: none
    """
    _name = "account.journal.view"
    _inherit = 'account.journal.view'
    _description = "Journal View Inheritance"
    _columns = {
        'name': fields.char('Journal View', size=64, required=True,
                            translate=True),
        'columns_id': fields.one2many('account.journal.column', 'view_id',
                                      'Columns')
    }

    def _check_column(self, cr, uid, ids, context=None):
        '''
        Function _check_column: This function that controls if the columns of the journal view is empty.
        
        @return: Returns a false if the columns of the journal view is empty.
                 type: boolean
        '''
        for column in self.browse(cr, uid, ids, context=context):
            if column.columns_id:
                return True
            else:
                return False

    _constraints = [
        (_check_column,
         _("Configuration error! You must add at least one column."),
         ['columns_id']),
    ]

account_journal_view()
