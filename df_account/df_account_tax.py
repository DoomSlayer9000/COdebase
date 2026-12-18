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

from osv import fields
from osv import osv
from tools.translate import _
import pooler
from openerp.addons.account.account import account_tax 


class df_account_tax(osv.osv):
    """
    Class purpose:
        - Solution accounting class account tax of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Account Tax of OpenERP.

    Inherited model:
        - account.tax

    Model Fields:
        - indicator_id: { type: (many2one), help: (Indicator) }
        
        - amount: { type: (float), help: (For taxes of type percentage, enter % ratio between 0-1.) }
        
        - currency_id: { type: (many2one), help: (Forces all moves for this tax to have this secondary currency.) }

    Restrictions:
        - _check_amount_account_tax: (This function check to validate the sequence of the financial report)

    Related Views:
        - df_account_view_tax_form_inherit: {type : (form), inherit_id : (account.view_tax_form), redefinition_type: (after) }
        
        - df_account_view_tax_tree_inherit: {type : (tree), inherit_id : (account.view_tax_tree), redefinition_type: (after) }

    """
    def get_precision_tax():
        '''
        Function get_precision_tax: This function that look for the precision that he has openERP configured for the decimal.
        @return: Returns a tuple with the precision that he has OpenERP configured.
                type: tuple
        '''
        def change_digit_tax(cr):
            res = pooler.get_pool(cr.dbname).get('decimal.precision').precision_get(cr, 1, 'Account')
            return (16, res + 2)
        return change_digit_tax

    _name = 'account.tax'
    _inherit = 'account.tax'
    _description = 'Tax'
    _columns = {
        'indicator_id': fields.many2one('df.indicator', 'Indicator'),
        'amount': fields.float('Amount', required=True,
                               digits_compute=get_precision_tax(),
            help="For taxes of type percentage, enter % ratio between 0-1."),
        'currency_id': fields.many2one('res.currency', 'Currency', help="Forces all moves for this tax to have this currency."),
        }

    def _check_amount_account_tax(self, cr, uid, ids,
                                                 context=None):
        '''
        Function _check_amount_account_tax: This function check to validate the sequence of the financial report.
        @return: Returns True or False if you can to save​​.
                type: boolean
        '''
        obj_tax = self.browse(cr, uid, ids, context=context)[0]
        if obj_tax.type == 'percent' or obj_tax.type == 'fixed':
            if obj_tax.amount <= 0:
                return False
        
        return True

    def _check_currency_account_tax(self, cr, uid, ids, context=None):
        '''
        Function _check_currency_account_tax: This function check to validate the currency of the accounts.
        @return: Returns True or False if you can to save​​.
                type: boolean
        '''
        obj_tax = self.browse(cr, uid, ids, context=context)[0]
        if obj_tax.currency_id:
            if obj_tax.account_collected_id:
                if obj_tax.currency_id.id != obj_tax.account_collected_id.currency_id.id:
                    if obj_tax.currency_id.id == obj_tax.company_id.currency_id.id \
                       and not obj_tax.account_collected_id.currency_id:
                        pass
                    else:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the tax!\n'
                                               "The currency of the tax doesn't equals "
                                               'with the currency configured in the invoice tax account: "%s".\n'
                                               'Please check of operation.') % obj_tax.account_collected_id.name)
                        return False
            
            if obj_tax.account_paid_id:
                if obj_tax.currency_id.id != obj_tax.account_paid_id.currency_id.id:
                    if obj_tax.currency_id.id == obj_tax.company_id.currency_id.id \
                       and not obj_tax.account_paid_id.currency_id:
                        pass
                    else:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the tax!\n'
                                               "The currency of the tax doesn't equals "
                                               'with the currency configured in the refund tax account: "%s".\n'
                                               'Please check of operation.') % obj_tax.account_paid_id.name)
                        return False
        else:
            if obj_tax.account_collected_id:
                if obj_tax.account_collected_id.currency_id:
                    if obj_tax.account_collected_id.currency_id.id == obj_tax.company_id.currency_id.id:
                        pass
                    else:
                        raise osv.except_osv(_('Warning !'),
                                                 _('Can not create the tax!\n'
                                                   "The currency of the tax doesn't equals "
                                                   'with the currency configured in the invoice tax account: "%s".\n'
                                                   'Please check of operation.') % obj_tax.account_collected_id.name)
                        return False
            
            if obj_tax.account_paid_id:
                if obj_tax.account_paid_id.currency_id:
                    if obj_tax.account_paid_id.currency_id.id == obj_tax.company_id.currency_id.id:
                        pass
                    else:
                        raise osv.except_osv(_('Warning !'),
                                                 _('Can not create the tax!\n'
                                                   "The currency of the tax doesn't equals "
                                                   'with the currency configured in the refund tax account: "%s".\n'
                                                   'Please check of operation.') % obj_tax.account_paid_id.name)
                        return False
        
        return True

    _constraints = [
        (_check_amount_account_tax, "Can not create the tax"
                             "account because the amount is negative or zero.",
        ['amount']),
        (_check_currency_account_tax, "Can not create the tax"
                             "account because the currency of the tax doesn't equals "
                             "with the currency configured in the account.",
        ['currency_id']),
    ]

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
               context=None, count=False):
        '''
        This function search: Function that get redefines
        the behavior of the search method.
        @param args: args,
        @param offset: offset,
        @param limit: limit,
        @param order: order,
        @param context: context arguments, like lang, time zone,
        @param count: count,
        @return: Returns a dictionary that contains the total of stubs
        can be used.
        '''
        journal_pool = self.pool.get('account.journal')

        if context and context.get('type', False):
            if context.get('type') in ('out_invoice', 'out_refund'):
                args += [('type_tax_use', 'in', ['sale', 'all'])]
            elif context.get('type') in ('in_invoice', 'in_refund'):
                args += [('type_tax_use', 'in', ['purchase', 'all'])]

        context_journal = context.get('journal_id', False)
        if context and context_journal:
            journal = journal_pool.browse(cr, uid, context_journal)
            if journal.type in ('sale', 'purchase'):
                args += [('type_tax_use', 'in', [journal.type, 'all'])]
        
        return super(account_tax, self).search(cr, uid, args, offset, limit,
                                               order, context, count)

    def _search(self, cr, user, args, offset=0, limit=None, order=None,\
                    context=None, count=False, access_rights_uid=None):
        """
        Function _search: Overwrite of search() method of BaseModel.
                          Restricting that only retrieve tax associated to indicators.
                          Please see the description of the :py:meth:`~BaseModel.search`.
        """
        if context is None:
            context = {}
        domain = []
        if not context.get('account_tax_definition', False):
            args += [('indicator_id', '!=', False)]
        return super(df_account_tax, self)._search(cr, user, domain + args, \
                                                   offset=offset,
                                                   limit=limit,
                                                   order=order,
                                                   context=context,
                                                   count=count,
                                                   access_rights_uid=access_rights_uid)

df_account_tax()
