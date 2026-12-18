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

from osv import osv, fields
from tools.translate import _
import decimal_precision as dp
import tools
import re
import netsvc


class df_account_financial_report(osv.osv):
    """
    Class purpose:
        - Desoft solution to use Financial Account Report, Inherit from OpenERP.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the financial account report of OpenERP.

    Inherited model:
        - account.financial.report

    Model Fields:
        - show_in_document: { type: (boolean), help: (Check this field to show this report on document.) }

        - change_sign: { type: (boolean), help: (Check this field for change sign of the balance) }

        - balance: { type: (function), help: (Balance of the financial account report) }

        - account_template_ids: { type: (many2many), help: (Accounts associated with the financial report.) }

        - editable: { type: (boolean), help: (Check this field to edit this report on system) }

        - sumable: { type: (boolean), help: (Check this field to sum this report on document) }

    Related Views:
        - df_view_account_financial_report_form_inherit: {type : (form), inherit_id : (account.view_account_financial_report_form), redefinition_type: (after, replace) }

    """
    _name = "account.financial.report"
    _inherit = 'account.financial.report'
    _description = "Desoft account solution for Cuba companies"



    def _get_balance(self, cr, uid, ids, field_names, args, context=None):
        '''
        Function _get_balance: This function obtain balance of the financial report.

        @param filed_names: Name of the filed for the function.

        @return: dict with the balance of the account financial report​​.
                type: dict
        '''
        account_obj = self.pool.get('account.account')
        res = {}
        df_field = field_names[0]
        for report in self.browse(cr, uid, ids, context=context):
            if report.id in res:
                continue
            res[report.id] = dict((fn, 0.0) for fn in field_names)
            if report.type == 'accounts':
                # it's the sum of the linked accounts
                for a in report.account_ids:
                    for field in field_names:
                        df_field = field
                        res[report.id][field] += getattr(a, field)
                if report.change_sign and res[report.id][df_field] != 0.0:
                    res[report.id][df_field] = res[report.id][df_field] * -1
            elif report.type == 'account_type':
                # it's the sum the leaf accounts with such an account type
                report_types = [x.id for x in report.account_type_ids]
                account_ids = account_obj.search(cr, uid, [('user_type', 'in',
                    report_types), ('type', '!=', 'view')], context=context)
                for a in account_obj.browse(cr, uid, account_ids,
                                                context=context):
                    for field in field_names:
                        res[report.id][field] += getattr(a, field)
                if report.change_sign and res[report.id][df_field] != 0.0:
                    res[report.id][df_field] = res[report.id][df_field] * -1

            elif report.type == 'account_report' and report.account_report_id:
                # it's the amount of the linked report
                res2 = self._get_balance(cr, uid,
                         [report.account_report_id.id], field_names,
                         False, context=context)
                for key, value in res2.items():
                    for field in field_names:
                        res[report.id][field] += value[field]
                if report.change_sign and res[report.id][df_field] != 0.0:
                    res[report.id][df_field] = res[report.id][df_field] * -1
            elif report.type == 'sum':
                # it's the sum of the children of this account.report
                res2 = self._get_balance(cr, uid,
                                    [rec.id for rec in report.children_ids],
                                    field_names, False, context=context)
                for key, value in res2.items():                    
                    if self.browse(cr, uid, key, context=context).sumable:
                        for field in field_names:
                                res[report.id][field] += value[field]
                if report.change_sign and res[report.id][df_field] != 0.0:
                    res[report.id][df_field] = res[report.id][df_field] * -1
        a = res
        return res

    def onchange_sequence(self, cr, uid, ids, sequence, context=None):
        '''
        Function onchange_sequence: Function that controls that the sequence 
                                    can not be less than 0.

        @param sequence: sequence of the financial report.

        @return: dict with the result.
                type: dict
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        #chequear que se defina un número válido (mayor o igual a cero) para la
        #secuencia
        if sequence < 0:
            warning = {'title': _('Error!'),
                       'message': str(sequence)+" " + _("is not a valid number of sequence! It will be reseted to the default value. Please define a valid one.")
                       }
            res = {'sequence': 0}
            return {'value': res, 'warning': warning}

    def _check_sequence_account_financial_report(self, cr, uid, ids,
                                                 context=None):
        '''
        Function _check_sequence_account_financial_report: This function check to validate the sequence 
                                                           of the financial report.

        @return: True or False if you can to save​​.
        '''

        obj_fianancial_report = self.browse(cr, uid, ids, context=context)[0]
        if obj_fianancial_report.sequence <= 0:
            return False
        else:
            return True
        
    def name_search(self, cr, user, name, args=None, operator='ilike', context=None, limit=100): 
        '''
        Function search: Name search of the financial report.
        '''
        ids = self.search(cr, user, args)
        return self.name_get(cr, user, ids, context=context)
    
    def search(self, cr, uid, args, offset=0, limit=None, order=None,
            context=None, count=False):
        '''
        Function search: Search of the financial report.

        @return: Returns list of the find element
        '''
        
        ids_finder = super(df_account_financial_report, self).search(cr, uid, 
                             [('name','in',['Profit and Loss','Balance Sheet', 'Income', 'Expense', 'Assets','Liability' , 'Profit (Loss) to report' ])])
        if not args:
            args = []
        args.append(['id', 'not in', ids_finder])
        
        ids = super(df_account_financial_report, self).search(cr, uid, args, offset,
                  limit, order, context=context, count=count)        
        return  ids


    _columns = {
        'show_in_document': fields.boolean('Show in Document', help="Check this field to show this report on document."),
        'change_sign': fields.boolean('Change Operation'),
        'balance': fields.function(_get_balance, 'Balance', multi='balance'),
        'account_template_ids': fields.many2many('account.account.template',
                                'account_template_financial_report',
                                'report_line_id', 'account_template_id',
                                'Accounts'),
        'editable': fields.boolean('Editable'),
        'sumable':fields.boolean('Sumable'),
    }
    
    _defaults = {        
        'show_in_document': True,
        'editable': True,
        'sumable': True,
    }

df_account_financial_report()
