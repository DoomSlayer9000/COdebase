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


import logging
import time
import datetime
from dateutil.relativedelta import relativedelta
from operator import itemgetter
from os.path import join as opj
from tools.translate import _
from osv import fields, osv, orm
import netsvc
import tools
import decimal_precision as dp
import base64
import os
import random
import pooler
import re

_logger = logging.getLogger(__name__)


class df_wizard_multi_charts_accounts(osv.osv_memory):

    """
    Class purpose:
        - Desoft solution to use a cubans charts of accounts for cuban companies.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of chart of accounts wizard for cubans companies.

    Inherited model:
        - wizard.multi.charts.accounts

    Model Fields:
        - note: { type: (text), help: (Used to load the description of the selected chart of accounts) }

        - code_digits: { type: (integer), help: (Max quantity of digits for an account code) }

        - localization: { type: (function), help: (used to show the selected chart of accounts) }

    Related Views:
        - df.account.wizard.multi.chart.form.inherit: {type : (form), inherit_id : (account.view_wizard_multi_chart), redefinition_type: (add, update, replace) }

    """


    _name = 'wizard.multi.charts.accounts'
    _inherit = 'wizard.multi.charts.accounts'

    def _get_localization(self, cr, uid, ids, name, args, context=None):

        """
        This method is used to get the selected chart of accounts of account installer wizard.

        :returns: char
        """
        return context.get('localization', False)

    _columns = {
        'dual_currency': fields.boolean('Dual Currency'),
        'note': fields.text('Description'),
        'code_digits': fields.integer('# of Digits', required=False,
                                 help="No. of Digits to use for account code"),
        'localization': fields.function(_get_localization,
                                        string='localization',
                                        type='char', size=100),
        'purchase_tax_rate': fields.float('Purchase Tax(%)'),
        'has_account_move_all_control': fields.boolean('Restrictions in the Accounting Entries',
                                                   help="Mark 'Enabling restrictions in the Accounting Entries' "
                                                        "to enable the control of accounting entries for the journal."),
    }

    def _get_company_currency_format(self, cr, uid, fields, context=None):

        """
        This method is used to obtain the additional currency of company.

        :returns: char
        """

        curr_val = False

        if context.get('current_user_company_id', False):
            company = self.pool.get('res.company').browse(cr, uid,
                       context.get('current_user_company_id', False), context)
            if company.additional_currency_id:
                curr_val = True
        return curr_val

    def default_get(self, cr, uid, fields, context=None):

        """
        This method is used to load some fields of the chart of accounts wizard like: note, bank_accounts_id,
        purchase_tax_rate, sale_tax_rate, has_account_move_all_control.

        :returns: dictionary with all the values of the view correspondent to the char of accounts wizard
        """

        res = super(df_wizard_multi_charts_accounts, self).default_get(cr, uid,
                                                       fields, context=context)
        note = ''
        cht_template_id = res.get('chart_template_id', False)
        if cht_template_id:
            note = self.pool.get('account.chart.template').\
                        browse(cr, uid, cht_template_id, context=context).note
        if 'note' in fields:
            res.update({'note': note})
        if 'bank_accounts_id' in fields:
                res.update({'bank_accounts_id': []})
        res.update({
            'purchase_tax_rate': 0.0,
            'sale_tax_rate': 0.0,
        })
        res.update({
            'has_account_move_all_control': True
        })
        return res

    def onchange_dual_currency(self, cr, uid, ids, dual_currency=None,
                                       context=None):

        """
        This method is used to update fields: note and chart_template_id in case of dual currency field is selected.

        :param dual_currency: Dual Currency.
        :returns: dictionary with the new values of fields: note and chart_template_id.
        """

        values = {}

        if context is None:
            context = {}

        if dual_currency is not None:
            values['chart_template_id'] = 0
            values['note'] = ''
        return {'value': values}

    def onchange_chart_template_id(self, cr, uid, ids, chart_template_id=None,
                                       context=None):

        """
        This method is used to update field: note in case of chat_template_id field is selected.

        :param chart_temp_id: Chart Template Id.
        :returns: dictionary with the new values of field: note .
        """

        values = {}

        if context is None:
            context = {}

        if chart_template_id is not None:
            if chart_template_id:
                if type(chart_template_id).__name__ == 'list':
                    chTemplate = self.pool.get('account.chart.template').\
                        browse(cr, uid, chart_template_id[0], context=context)
                else:
                    chTemplate = self.pool.get('account.chart.template').\
                            browse(cr, uid, chart_template_id, context=context)
                values['note'] = chTemplate.note

        return {'value': values}

    def generate_journals(self, cr, uid, chart_template_id, acc_template_ref, company_id, context=None):
        '''
        Function generate_journals: Used for creating journals.

        @param chart_temp_id: Chart Template Id.
        @param acc_template_ref: Account templates reference.
        @param company_id: company_id selected from wizard.multi.charts.accounts.
        @returns: True
        '''
        journal_data = self._prepare_all_journals(cr, uid, chart_template_id, acc_template_ref, company_id, context=context)
        for vals_journal in journal_data:
            self.check_created_journals(cr, uid, vals_journal, company_id, context=context)
        return True

    def _prepare_all_journals(self, cr, uid, chart_template_id, acc_template_ref, company_id, context=None):
        '''
        Function _prepare_all_journals: Prepare all journals for the creation 
                in the installation of the module.
        @param chart_template_id: Chart Template Id.
                    type: integer
                    default value: False
        @param acc_template_ref: Account templates reference.
                    type: integer
        @param company_id: company_id selected from wizard.multi.charts.accounts.
                    type: dict
        @return: Returns journals list.
                type: list
        '''
        def _get_analytic_journal(journal_type):
            '''
            Function _get_analytic_journal: Get the analytic journal by journal
                    in the installation of the module.
            @param journal_type: Type of the Journal.
                    type: str
            @return: Returns analytic journals.
            '''
            data = False
            if journal_type in ('sale', 'sale_refund'):
                data = obj_data.get_object_reference(cr, uid, 'account', 'analytic_journal_sale') 
            elif journal_type in ('purchase', 'purchase_refund'):
                pass
            elif journal_type == 'general':
                pass
            return data and data[1] or False

        def _get_default_account(journal_type, type='debit'):
            '''
            Function _get_default_account: Get the default accounts by journal
                    in the installation of the module.
            @param journal_type: Type of the Journal.
                    type: str
            @param type: Type of the Account.
                    type: str
                    default: debit
            @return: Returns default account for the journal.
            '''
            default_account = False
            if journal_type in ('sale', 'sale_refund'):
                default_account = acc_template_ref.get(template.property_account_income_categ.id)
            elif journal_type in ('purchase', 'purchase_refund'):
                default_account = acc_template_ref.get(template.property_account_expense_categ.id)
            elif journal_type == 'situation':
                if type == 'debit':
                    default_account = acc_template_ref.get(template.property_account_expense_opening.id)
                else:
                    default_account = acc_template_ref.get(template.property_account_income_opening.id)
            return default_account
        
        def _get_default_analysis():
            '''
            Function _get_default_analysis: Get the default analysis by journal
                    in the installation of the module.
            @return: Returns analysis for the journal.
                    type: list
            '''
            analysis_type_internal = self.pool.get('journal.analysis.type.internal')
            ids_expense = analysis_type_internal.search(cr, uid,[('code', '=','expense')])
            ids_receivable = analysis_type_internal.search(cr, uid,[('code', '=','receivable')])
            ids_payable = analysis_type_internal.search(cr, uid,[('code', '=','payable')])
            
            return [[0, False, {'require_indicator': True,'require_analytic_account': True, 'require_parent': False,'internal_type': ids_expense[0]}],
                    [0, False, {'require_indicator': False,'require_analytic_account': False, 'require_parent': True,'internal_type': ids_receivable[0]}],
                    [0, False, {'require_indicator': False,'require_analytic_account': False, 'require_parent': True,'internal_type': ids_payable[0]}]]
        
        def _get_default_black_list():
            '''
            Function _get_default_black_list: Get the default black list by journal
                    in the installation of the module.
            @return: Returns black list for the journal.
                    type: list
            '''
            black_list = []
            black_list.append(u'expense')
            black_list.append(u'receivable')
            black_list.append(u'payable')
            
            return black_list

        def _get_view_id(journal_type):
            '''
            Function _get_view_id: Get the journal views by journal
                    in the installation of the module.
            @param journal_type: Type of the Journal.
                    type: str
            @return: Returns journal views for the journal.
            '''
            if journal_type in ('general', 'situation'):
                data = obj_data.get_object_reference(cr, uid, 'account', 'account_journal_view')
            elif journal_type in ('sale_refund', 'purchase_refund'):
                data = obj_data.get_object_reference(cr, uid, 'account', 'account_sp_refund_journal_view') 
            else:
                data = obj_data.get_object_reference(cr, uid, 'account', 'account_sp_journal_view')
            return data and data[1] or False

        journal_names = {
            'sale': _('Sales Journal'),
            'purchase': _('Purchase Journal'),
            'sale_refund': _('Sales Refund Journal'),
            'purchase_refund': _('Purchase Refund Journal'),
            'general': _('Miscellaneous Journal'),
            'situation': _('Opening Entries Journal'),
        }
        journal_codes = {
            'sale': _('SAJ'),
            'purchase': _('EXJ'),
            'sale_refund': _('SCNJ'),
            'purchase_refund': _('ECNJ'),
            'general': _('MISC'),
            'situation': _('OPEJ'),
        }

        obj_data = self.pool.get('ir.model.data')
        analytic_journal_obj = self.pool.get('account.analytic.journal')
        template = self.pool.get('account.chart.template').browse(cr, uid, chart_template_id, context=context)

        journal_data = []
        for journal_type in ['sale', 'purchase', 'sale_refund', 'purchase_refund', 'general', 'situation']:
            vals = {
                'type': journal_type,
                'name': journal_names[journal_type],
                'code': journal_codes[journal_type],
                'company_id': company_id,
                'centralisation': journal_type == 'situation',
                'view_id': _get_view_id(journal_type),
                'analytic_journal_id': _get_analytic_journal(journal_type),
                'default_credit_account_id': _get_default_account(journal_type, 'credit'),
                'default_debit_account_id': _get_default_account(journal_type, 'debit'),
                'require_analysis':True,
                'analysis':_get_default_analysis(),
                'black_list':_get_default_black_list()
            }
            journal_data.append(vals)
        return journal_data

    def execute(self, cr, uid, ids, context=None):
        '''
        Function execute: This function is called at the confirmation of the wizard to generate the COA from the templates. It will read
                          all the provided information to create the accounts, the banks, the journals, the taxes, the tax codes, the
                          accounting properties... accordingly for the chosen company.

        @return: Return the creation of the dashboard.
                 type:disc
        '''
        ir_values_obj = self.pool.get('ir.values')
        obj_wizard = self.browse(cr, uid, ids[0])
        company_id = obj_wizard.company_id.id
        #Update value has_account_move_all_control in company
        list_temp = []
        list_temp.append(company_id)
        self.pool.get('res.company').write(cr, uid, list_temp, {'has_account_move_all_control': obj_wizard.has_account_move_all_control })
        # If the floats for sale/purchase rates have been filled, create templates from them
        self._create_tax_templates_from_rates(cr, uid, obj_wizard, company_id, context=context)

        # Install all the templates objects and generate the real objects
        acc_template_ref, taxes_ref, tax_code_ref = self._install_template(cr, uid, obj_wizard.chart_template_id.id, company_id, code_digits=obj_wizard.code_digits, obj_wizard=obj_wizard, context=context)

        # write values of default taxes for product
        if obj_wizard.sale_tax and taxes_ref:
            ir_values_obj.set(cr, uid, key='default', key2=False, name="taxes_id", company=company_id,
                                models =[('product.product',False)], value=[taxes_ref[obj_wizard.sale_tax.id]])
        if obj_wizard.purchase_tax and taxes_ref:
                ir_values_obj.set(cr, uid, key='default', key2=False, name="supplier_taxes_id", company=company_id,
                                models =[('product.product',False)], value=[taxes_ref[obj_wizard.purchase_tax.id]])
                
        localization = obj_wizard.chart_template_id.localization
        dual_currency=False
        if localization.find('_dc')!=-1:
            dual_currency = True
        
        if not self.pool.get('df.load.dual.currency').search(cr, uid, []):
            self.pool.get('df.load.dual.currency').create(cr, uid, {'dual_currency':dual_currency}) 
        else:
            ids=self.pool.get('df.load.dual.currency').search(cr, uid, [])
            for obj in self.pool.get('df.load.dual.currency').browse(cr, uid, ids):
                self.pool.get('df.load.dual.currency').write(cr, uid,[obj.id], {'dual_currency':dual_currency})
        
        # Create Bank journals
        self._create_bank_journals_from_o2m(cr, uid, obj_wizard, company_id, acc_template_ref, context=context)
        action = {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'board.board',
            'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'account', 'board_account_form')[1],
            'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'account', 'menu_finance')[1]
        }
        return action

df_wizard_multi_charts_accounts()


class df_account_chart_template(osv.osv):

    """
    Class purpose:
        - Desoft solution to add dual currency mode to a chart template.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of chart of accounts template.

    Inherited model:
        - account.chart.template

    Model Fields:
        - note: { type: (text), help: (Used to load the description of the selected chart of accounts) }

        - localization: { type: (function), help: (used to show the selected chart of accounts) }

    """

    _name = "account.chart.template"
    _inherit = 'account.chart.template'

    _columns = {
        'dual_curr': fields.boolean('Dual Currency',
            help="This boolean helps you to choose if you want to use dual "
               "currency mode or not."),
        'note': fields.text('Description'),
        'localization': fields.char('Localization_rel', size=500),
    }

    _defaults = {
        'dual_curr': False,
    }

    '''
    def name_get(self, cr, uid, ids, context=None):
        var = []

        if context.get('dualcurrency',False):

            dcurrency =  context.get('dualcurrency')
            ids = self.pool.get('account.chart.template').search(cr, uid, \
                             [('dual_curr', '=', dcurrency)], context=context)

            if ids:
                acc_chart = self.browse(cr, uid, ids)
                for acc in acc_chart:
                    var.append((acc.id,acc.name))
        return var
    '''

df_account_chart_template()


class df_module(osv.osv):

    """
    Class purpose:
        - Desoft solution to search only the cuban charts of accounts in the wizard of chart of accounts.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the search functionality to only search the cuban chart of accounts.

    Inherited model:
        - ir.module.module

    """

    _name = 'ir.module.module'
    _inherit = 'ir.module.module'
    _description = "Module"

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
               context=None, count=False):
        """
        This method is used to search the cuban localizations for cuban chart of accounts.

        :returns: list of localizations ids
        """

        if context is None:
            context = {}
        ids = super(df_module, self).search(cr, uid, args,
                offset, limit, order, context, count)
        if context.get('_cu', False):
            modules_obj = self.browse(cr, uid, ids, context=context)
            ids = []
            for m in modules_obj:
                if m.name.find('_cu') != -1:
                    if context.get('_dc', False) and m.name.find('_dc') != -1 :
                        ids.append(m.id)
                    elif m.name.find('_dc') == -1:
                        ids.append(m.id)
        return ids
df_module()


class df_account_installer(osv.osv_memory):

    """
    Class purpose:
        - Desoft solution to install the cuban charts of accounts for cuban companies.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the chart of accounts installer wizard for cubans companies.

    Inherited model:
        - account.installer

    Model Fields:
        - charts: { type: (selection), help: (Installs localized accounting charts, to match as closely as "
                 "possible the accounting needs of your company based on your "
                 "country.) }

    Related Views:
        - df.account.installer.form.inherit: {type : (form), inherit_id : (account.view_wizard_multi_chart), redefinition_type: (add, update, replace) }

    """

    _name = 'account.installer'
    _inherit = 'account.installer'

    def _get_charts(self, cr, uid, context=None):
        """
        This method is used to obtain all the cuban charts of accounts.

        :returns: list of charts ids
        """

        modules = self.pool.get('ir.module.module')
        # Looking for the module with the 'Account Charts' category
        category_name, category_id = self.pool.get('ir.model.data').\
        get_object_reference(cr, uid, 'base',
                              'module_category_localization_account_charts')
        
        context.update({'_cu': True})
        if not self.pool.get('df.load.dual.currency').search(cr, uid, [('dual_currency', '=', False)]):
             context.update({'_dc': True})
        else:
            context.update({'_dc': False})
        ids = modules.\
        search(cr, uid, [('category_id', '=', category_id)], context=context)
        charts = list(
            sorted(((m.name, m.shortdesc)
                    for m in modules.browse(cr, uid, ids, context=context)),
                   key=itemgetter(1)))
        #charts.insert(0, ('configurable', 'Generic Chart Of Accounts'))
        return charts

    _columns = {
        # Accounting
        'charts': fields.selection(_get_charts, 'Chart of Accounts',
                required=True,
        help="Installs localized accounting charts, to match as closely as "
                 "possible the accounting needs of your company based on your "
                 "country."),
    }

    _defaults = {
        'charts': lambda self, cr, uid, c: self._get_charts(cr, uid,
                                                            context=c)[0],
    }

    def _get_company_currency_format(self, cr, uid, fields, context=None):

        """
        This method is used to obtain the additional currency of company.

        :returns: char
        """

        curr_val = False

        if context.get('current_user_company_id', False):
            company = self.pool.get('res.company').browse(cr, uid,
                       context.get('current_user_company_id', False), context)
            if company.additional_currency_id:
                curr_val = True
        return curr_val

    def _uninstall(self, cr, uid, ids, context=None):

        """
        This method is used to uninstall a previous installed chart of accounts.

        :returns: None
        """

        modules = self.pool.get('ir.module.module')
        modules.write(cr, uid, ids, {'state': 'uninstalled'})

    def execute(self, cr, uid, ids, context=None):

        """
        This method is used to install a chart of accounts.

        :returns: None
        """

        super(df_account_installer, self).execute_simple(cr, uid, ids,
                                                     context=context)
        cr.execute('DELETE FROM account_chart_template')
        cr.execute('DELETE FROM account_account_template')
        cad = '%l10n_cu%'
        modules = self.pool.get('ir.module.module')
        m_ids = modules.search(cr, uid, [('name', 'like', cad)])

        self._uninstall(cr, uid, m_ids, context=context)

        localization = context.get('localization', False)
        #self._get_company_currency_format(cr,uid,fields,context)
        to_install = list(self.modules_to_install(
            cr, uid, ids, context=context))
        #dual_curr = 'df_dual_currency' in to_install
        _logger.info('Selecting addons %s to install', to_install)
        modules.state_update(
            cr, uid,
            modules.search(cr, uid, [('name', 'in', to_install)]),
            'to install', ['uninstalled'], context=context)
        cr.commit()
        #TOFIX: after remove this statement, installation wizard is fail
        new_db, self.pool = pooler.restart_pool(cr.dbname, update_module=True)
        cr.execute('UPDATE account_chart_template SET localization=%s',
                                                        (str(localization),))

df_account_installer()


class df_account_account_template(osv.osv):

    """
    Class purpose:
        - Desoft solution to add dual currency mode to an account template.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of accounts template.

    Inherited model:
        - account.account.template

    Model Fields:
        - user_code: { type: (char), help: (Account Code by level, for example:\n"
            "Level 1: xxx  --> control account\n"
            "level 2: xx   --> currency type\n"
            "level 3: xxxx --> subaccount\n"
            "level 4: xxxx --> analysis\n"
            "level 5: xxxx --> subanalysis\n"
            "level n: xxxx --> others\n) }

        - nature: { type: (selection), help: (This attribute is reflected as such natures can have accounts.\n
                    'Creditor': Represents the income obtained by the entity sales of their
                    products or services. So its natural balance creditor.\n
                    'Debitor': Represents the costs incurred by the entity in the course
                    of its business. So its natural balance debtor.\n
                    'Mixed': In certain periods or operations may behave in different
                     ways depending on their balance), [('creditor', 'Creditor'), ('debitor', 'Debitor'),
                    ('mixed', 'Mixed'), ] }

        - type: { type: (selection), help: (The 'Internal Type' is used for features available on "
                            "different types of accounts.\n"
                            "View: Can not have journal items.\n"
                            "Consolidation: Are accounts that can have children accounts for "
                            "multi-company consolidations.\n "
                            "Payable/Receivable: Are for partners accounts (for debit/credit "
                            "computations).\n "
                            "Income: Represents the income obtained by the entity sales of "
                            "their products or services. \n"
                            "Expense: Represents costs incurred by the entity in the course "
                            "of its business. \n"
                            "Result: Closing accounts nominal accounts. \n"
                            "Closed: For depreciated accounts), [('view', 'View'),('other', 'Regular'),
                                                    ('income', 'Income'),('expense', 'Expense'),('receivable', 'Receivable'),
                                                    ('payable', 'Payable'),('liquidity', 'Liquidity'),
                                                    ('consolidation', 'Consolidation'),('result', 'Result'),
                                                    ('closed', 'Closed'),] }
        - format_id: { type: (many2one), help: (Id reference the format associated to the account template) }

        - without_balance: {type: (boolean), help: (This field : configure the mixed nature accounts to use them with or without balance at periods close) }

    """

    _name = "account.account.template"
    _inherit = 'account.account.template'

    _columns = {
        'user_code': fields.char('Account Code', size=64, required=True,
                                 select=1,
            help="Account Code by level, for example:\n"
            "Level 1: xxx  --> control account\n"
            "level 2: xx   --> currency type\n"
            "level 3: xxxx --> subaccount\n"
            "level 4: xxxx --> analysis\n"
            "level 5: xxxx --> subanalysis\n"
            "level n: xxxx --> others\n"
            ),
        'nature': fields.selection([
            ('creditor', 'Creditor'),
            ('debitor', 'Debitor'),
             ('mixed', 'Mixed'), ], 'Nature Type', required=True,
        help='''
        This attribute is reflected as such natures can have accounts.\n
        'Creditor': Represents the income obtained by the entity sales of their
        products or services. So its natural balance creditor.\n
        'Debitor': Represents the costs incurred by the entity in the course
        of its business. So its natural balance debtor.\n
        'Mixed': In certain periods or operations may behave in different
         ways depending on their balance. '''),
        'type': fields.selection([
                    ('view', 'View'),
                    ('other', 'Regular'),
                    ('income', 'Income'),
                    ('expense', 'Expense'),
                    ('receivable', 'Receivable'),
                    ('payable', 'Payable'),
                    ('liquidity', 'Liquidity'),
                    ('consolidation', 'Consolidation'),
                    ('result', 'Result'),
                    ('closed', 'Closed'),
                ], 'Internal Type', required=True,
        help="The 'Internal Type' is used for features available on "
            "different types of accounts.\n"
            "View: Can not have journal items.\n"
            "Consolidation: Are accounts that can have children accounts for "
            "multi-company consolidations.\n "
            "Payable/Receivable: Are for partners accounts (for debit/credit "
            "computations).\n "
            "Income: Represents the income obtained by the entity sales of "
            "their products or services. \n"
            "Expense: Represents costs incurred by the entity in the course "
            "of its business. \n"
            "Result: Closing accounts nominal accounts. \n"
            "Closed: For depreciated accounts. "),
       'format_id':
            fields.many2one('df.format', string='Company Format'),
       'without_balance': fields.boolean(string='Without balance at periods close',help="This field : configure the mixed nature accounts to use them with or without balance at periods close."),
    }

    def get_company_secondary_currency(self, cr, uid, cmp_id, context):
        """
        This method is used to obtain the additional currency of company.

        :returns: char
        """

        company_additional_currency_id = self.pool.get('res.company').\
            browse(cr, uid, cmp_id, context=context).additional_currency_id
        return company_additional_currency_id.id

    def generate_account(self, cr, uid, chart_template_id, tax_template_ref,
                  acc_template_ref, code_digits, company_id, context=None):
        """
        This method for generating accounts from templates.

        @param chart_template_id: id of the chart template chosen in the wizard
        @param tax_template_ref: Taxes templates reference for write taxes_id \
        in account_account.
        @param acc_template_ref: dictionary with the mappping between the \
        account templates and the real accounts.
        @param code_digits: number of digits got from \
        wizard.multi.charts.accounts, this is use for account code.
        @param company_id: company_id selected from \
        wizard.multi.charts.accounts.
        @returns: return acc_template_ref for reference purpose.
        @rtype: dict
        """
        if context is None:
            context = {}
        obj_acc = self.pool.get('account.account')
        company_name = self.pool.get('res.company').\
        browse(cr, uid, company_id, context=context).name
        template = self.pool.get('account.chart.template').\
        browse(cr, uid, chart_template_id, context=context)
        #deactivate the parent_store functionnality on account_account for
        #rapidity purpose
        ctx = context.copy()
        ctx.update({'defer_parent_store_computation': True})
        level_ref = {}
        children_acc_criteria = [('chart_template_id', '=', chart_template_id)]
        if template.account_root_id.id:
            children_acc_criteria = ['|'] + children_acc_criteria +\
             ['&', ('parent_id', 'child_of', [template.account_root_id.id]),\
              ('chart_template_id', '=', False)]
        children_acc_template = self.search(cr, uid, [('nocreate', '!=',
                                True)] + children_acc_criteria, order='id')
        for account_template in self.browse(cr, uid, children_acc_template,
                                             context=context):
            # skip the root of COA if it's not the main one
            if (template.account_root_id.id == account_template.id) and \
                                                            template.parent_id:
                continue
            tax_ids = []
            for tax in account_template.tax_ids:
                tax_ids.append(tax_template_ref[tax.id])

            code_main = account_template.code and len(account_template.code)\
                                                                         or 0
            code_acc = account_template.code or ''
            if code_main > 0 and code_main <= code_digits and \
                                            account_template.type != 'view':
                code_acc = str(code_acc) + \
                (str('0' * (code_digits - code_main)))
            parent_id = account_template.parent_id and ((account_template.\
             parent_id.id in acc_template_ref) and \
                    acc_template_ref[account_template.parent_id.id]) or False
            #the level as to be given as well at the creation time, because of
            #the defer_parent_store_computation in
            #context. Indeed because of this, the parent_left and parent_right
            #are not computed and thus the child_of
            #operator does not return the expected values, with result of
            #having the level field not computed at all.
            if parent_id:
                level = parent_id in level_ref and level_ref[parent_id] + 1 or\
                obj_acc._get_level(cr, uid, [parent_id], 'level', None,
                                             context=context)[parent_id] + 1
            else:
                level = 0

            if account_template.user_code == 'None':
                account_template.user_code = code_acc

            currency_id = account_template.currency_id \
                            and account_template.currency_id.id or False

            if re.match("[0-9]{1,6}-02$", code_acc.encode('utf-8')) == None:
                pass
            else:
                currency_id = self.\
                get_company_secondary_currency(cr, uid, company_id, context)

            if re.match("[0-9]{1,6}-02-[0-9]{1,6}$",
                        code_acc.encode('utf-8')) == None:
                pass
            else:
                currency_id = self.\
                get_company_secondary_currency(cr, uid, company_id, context)

            vals = {
                'name': (template.account_root_id.id == account_template.id) \
                    and company_name or account_template.name,
                'currency_id': currency_id,
                'code': code_acc,
                'type': account_template.type,
                'user_type': account_template.user_type and \
                    account_template.user_type.id or False,
                'reconcile': account_template.reconcile,
                'shortcut': account_template.shortcut,
                'note': account_template.note,
                'financial_report_ids': account_template.financial_report_ids \
                and [(6, 0, [x.id for x in \
                           account_template.financial_report_ids])] or False,
                'parent_id': parent_id,
                'tax_ids': [(6, 0, tax_ids)],
                'company_id': company_id,
                'level': level,
                'user_code': account_template.user_code,
                'nature': account_template.nature,
                'format_id': account_template.format_id.id,
                'without_balance': account_template.without_balance and account_template.without_balance
            }
            new_account = obj_acc.create(cr, uid, vals, context=ctx)
            acc_template_ref[account_template.id] = new_account
            level_ref[new_account] = level

        #reactivate the parent_store functionnality on account_account
        obj_acc._parent_store_compute(cr)
        self.pool.get('df.format')._update_state_format(cr, uid, context=None)
        return acc_template_ref

df_account_account_template()
