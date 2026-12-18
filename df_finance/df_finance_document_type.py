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
from osv import orm
from tools.translate import _
import tools
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_TYPES


class df_finance_document_type(osv.osv):
    """
    This class allows you to define the types of financial documents.
    type: type selection, help="Type's name.",
                          ('check', _('Check')),
                          ('transfer', _('Transfer')),
                          ('change_letter', _('Change letter')),
                          ('be_payment', _('Be payment')),
                          ('onat_model', _('ONAT Model')),
                          ('liquidity_letter', _('Liquidity letter')),
                          ('credit_letter', _('Credit letter')),
                          ('surcharge', _('Surcharge')),
                          ('banking_commission', _('banking Commission')),
                          ('adjustment', _('Adjustment')),
                          ('automated_payments', _('Automated Payments')),
                          ('automated_charges', _('Automated Charges')),
                          ('cash_income_receipt', _('Cash Income Receipt')),
                          ('check_income_receipt', _('Check Income Receipt')),
                          ('advanced_traveler_payment',
                                           _('Advanced Traveler Payment')),
                          ('advanced_petty_payment',
                                          _('Advanced Petty Payment')),
                          ('petty_payment_voucher',
                                          _('Petty Payment Voucher')),
                          ('check_deposit', _('Check Deposit')),
                          ('cash_deposit', _('Cash Deposit')),
                          ('reimbursement', _('Reimbursement')),
    life: type integer, help="Expiration time of document in days.",
     _sql_constraints: type_uniq, The type of document must be unique.
    """
    _name = 'df.finance.document.type'
    _rec_name = 'type'
    _rec_name = 'type'

    def name_get(self, cr, uid, ids, context=None):
        """
        This function name_get: Function that redefines the string that is
        displayed in a field relating to this model..
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a list that contains the string that is
        displayed in a field relating to this model.
        """
        if context is None:
            context = {}
        var = []
        document_types = [
                           ('check', _('Check')),
                           ('transfer', _('Transfer')),
                           ('surcharge', _('Surcharge')),
                           ('banking_commission', _('banking Commission')),
                           ('adjustment', _('Adjustment')),
                           ('automated_payments', _('Automated Payments')),
                           ('automated_charges', _('Automated Charges')),
                       ]
        if 'bank' in context and context['bank'] == True:
            ids = self.search(cr, uid, [], context=context)
            if ids:
                for parent in self.browse(cr, uid, ids, context):
                    for t in document_types:
                        if parent.type == t[0]:
                            var.append((parent.id, (_(t[1]) + ' - ' +
                                            str(parent.life) + _(' days'))))
        else:
            if ids:
                for parent in self.browse(cr, uid, ids, context):
                    for t in DOCUMENT_TYPES:
                        if parent.type == t[0]:
                            var.append((parent.id, (_(t[1]) + ' - ' +
                                            str(parent.life) + _(' days'))))
        return var

    def search(self, cr, user, args, offset=0, limit=None, order=None,
               context=None, count=False):
        """
        This function search: Function that get redefines
        the behavior of the search method.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param args: args,
        @param offset: offset,
        @param limit: limit,
        @param order: order,
        @param context: context arguments, like lang, time zone,
        @param count: count,
        @return: Returns a dictionary that contains the total of stubs
        can be used.
        """
        if context is None:
            context = {}
        if 'bank' in context and context['bank'] == True:
            return super(df_finance_document_type, self).search(cr, user,
                 [('type', 'in', ['check', 'transfer', 'surcharge',
                                  'banking_commission', 'adjustment',
                                  'automated_payments', 'automated_charges'])],
                                offset, limit, order, context, count)
        return super(df_finance_document_type, self).search(cr, user, args,
                                offset, limit, order, context, count)

    _columns = {
                'type':
                    fields.selection(DOCUMENT_TYPES, 'Type',
                                     required=True,
                                     readonly=True,
                                     help="Type's name."),
                'life':
                    fields.integer('Life(days)', required=False,
                               help="Expiration time of document in days."),
            }
    
    _sql_constraints = [
                        ('type_uniq',
                         'unique (type,company_id)',
                         'The type of document must be unique!.'),
    ]

df_finance_document_type()
