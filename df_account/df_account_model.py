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
import time
import datetime
from datetime import datetime
from dateutil.relativedelta import relativedelta


class df_account_model(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Model.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Model of OpenERP.

    Inherited model:
        - account.model

    Model Fields:
        - company_id: { type: (related), help: (Company used in the model) }

    Restrictions:
        - _check_debit_credit_total: (The sum of debits must be equal
                                      to the sum of credits and both greater
                                      than zero)

    Related Views: none
    """
    _name = "account.model"
    _inherit = "account.model"
    _description = "Account Model"
    _columns = {
        'company_id': fields.related('journal_id', 'company_id',
                                     type='many2one', relation='res.company',
                                     string='Company', store=True,
                                     readonly=True),
    }

    _defaults = {
        'company_id': lambda s, cr, uid, c:
    s.pool.get('res.company')._company_default_get(cr, uid, 'account.model',
                                                   context=c),
    }

    def _check_debit_credit_total(self, cr, uid, ids, context=None):
        """
        Function _check_currency_account_res_parnter_bank: This function check that the sum of debits 
                                                            must be equal to the sum of credits and 
                                                            both greater than zero
        @return: Returns true if he sum of debits must be equal to the sum of credits and 
                 both greater than zero
                type: boolean
        """
        account_model = self.browse(cr, uid, ids[0], context)
        total_debits = total_credits = 0.0

        for line in account_model.lines_id:
            total_debits += line.debit
            total_credits += line.credit

        if total_debits != total_credits or total_debits * total_credits == 0:
            return False

        return True

    _constraints = [
        (_check_debit_credit_total, _("Error! The sum of debits must be equal "
                                      "to the sum of credits and both greater "
                                      "than zero!"), ['lines_id']),
    ]

    def generate(self, cr, uid, ids, datas={}, context=None):
        """
        Function generate: This function generate account move and account move line
        
        @param datas: Data to generate.
        
        @return: Returns a dict with the generate data.
        """
        move_ids = []
        entry = {}
        account_move_obj = self.pool.get('account.move')
        account_move_line_obj = self.pool.get('account.move.line')
        pt_obj = self.pool.get('account.payment.term')
        period_obj = self.pool.get('account.period')

        if context is None:
            context = {}

        if datas.get('date', False):
            context.update({'date': datas['date']})

        move_date = context.get('date', time.strftime('%Y-%m-%d'))
        move_date = datetime.strptime(move_date, "%Y-%m-%d")
        for model in self.browse(cr, uid, ids, context=context):
            ctx = context.copy()
            ctx.update({'company_id': model.company_id.id})
            period_ids = period_obj.find(cr, uid, dt=context.get('date',
                                                                 False),
                                         context=ctx)
            period_id = period_ids and period_ids[0] or False
            ctx.update({'journal_id': model.journal_id.id,
                        'period_id': period_id})
            try:
                entry['name'] = model.name % {'year': move_date.strftime('%Y'),
                                            'month': move_date.strftime('%m'),
                                        'date': move_date.strftime('%Y-%m')}
            except:
                raise osv.except_osv(_('Wrong model !'),
                                     _("You have a wrong expression '%(...)s' "
                                       "in your model !"))
            move_id = account_move_obj.create(cr, uid, {
                'ref': entry['name'],
                'period_id': period_id,
                'journal_id': model.journal_id.id,
                'date': context.get('date', fields.date.context_today(self, cr,
                                                    uid, context=context),),
                'narration': model.name
            })
            move_ids.append(move_id)
            for line in model.lines_id:
                analytic_account_id = False
                indicator_id = False
                if line.analytic_account_id:
                    if not model.journal_id.analytic_journal_id:
                        raise osv.except_osv(_('No Analytic Journal !'),
                                             _("You have to define an "
                                               "analytic journal on the '%s' "
                                               "journal!") %
                                             (model.journal_id.name,))
                    analytic_account_id = line.analytic_account_id.id
                    indicator_id = line.indicator_id.id
                val = {
                    'move_id': move_id,
                    'journal_id': model.journal_id.id,
                    'period_id': period_id,
                    'analytic_account_id': analytic_account_id,
                    'indicator_id': indicator_id
                }

                date_maturity = context.get('date', time.strftime('%Y-%m-%d'))
                if line.date_maturity == 'partner':
                    if not line.partner_id:
                        raise osv.except_osv(_('Error !'),
                                             _("Maturity date of entry line "
                                               "generated by model line '%s' "
                                               "of model '%s' is based on "
                                               "partner payment term!" \
                                               "\nPlease define partner on "
                                               "it!") % (line.name,
                                                         model.name))
                    if line.partner_id.property_payment_term:
                        payment_term_id = line.partner_id.\
                                                    property_payment_term.id
                        pterm_list = pt_obj.compute(cr, uid, payment_term_id,
                                            value=1, date_ref=date_maturity)
                        if pterm_list:
                            pterm_list = [l[0] for l in pterm_list]
                            pterm_list.sort()
                            date_maturity = pterm_list[-1]

                val.update({
                    'name': line.name,
                    'quantity': line.quantity,
                    'debit': line.debit,
                    'credit': line.credit,
                    'account_id': line.account_id.id,
                    'move_id': move_id,
                    'partner_id': line.partner_id.id,
                    'date': context.get('date',
                                        fields.date.context_today(self, cr,
                                                        uid, context=context)),
                    'date_maturity': date_maturity
                })
                account_move_line_obj.create(cr, uid, val, context=ctx)

        return move_ids

df_account_model()


class account_model_line(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Model Line.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Model of OpenERP.

    Inherited model:
        - account.model.line

    Model Fields:
        - indicator_id: { type: (many2one), help: (Expense Element) }

        - sequence: { type: (integer), help: (The sequence field is used to order
                                              the resources from lower sequences to
                                              higher ones.) }

        - test: { type: (char), help: (Label.) }

    Restrictions:
        - _check_sequence_account_model_line: (This function check to validate the 
                                               sequence of the financial report.)

        - _check_both_distinct_zero: (This function check to validate that both, 
                                      'credit' and 'debit' fields can't"
                                      be equal to zero. Just one of them.)

        - _check_debit_or_credit_equal_zero: (One of the credit and
                                              debit fields must be equal to
                                              zero.)

    Related Views:
        - df_view_model_line_tree_inherit: {type : (tree), inherit_id : (account.view_model_line_tree), redefinition_type: (after) }

        - df_view_model_line_form_inherit: {type : (form), inherit_id : (account.view_model_line_form), redefinition_type: (after) }
    """
    _name = "account.model.line"
    _inherit = "account.model.line"
    _description = "Account Model Entries"
    _columns = {
        'indicator_id': fields.many2one('df.indicator', 'Expense Element',
                                        domain=[('type', '!=', 'view')]),
        'sequence': fields.integer('Sequence', required=True,
                                   help="The sequence field is used to order "
                                   "the resources from lower sequences to "
                                   "higher ones."),
        'test': fields.char('Label', size=64, required=False, readonly=False),
    }

    def _check_sequence_account_model_line(self, cr, uid, ids,
                                                 context=None):
        '''
        This function check to validate the sequence of the financial report.
        
        @return: True or False if you can to save​​.
                type: booelan
        '''
        obj_model_line = self.browse(cr, uid, ids, context=context)[0]
        if obj_model_line.sequence < 0:
            return False
        else:
            return True

    def _check_debit_or_credit_equal_zero(self, cr, uid, ids, context=None):
        '''
        Function _check_debit_or_credit_equal_zero: One of the credit and
                                                    debit fields must be equal to
                                                    zero.
        
        @return: True or False if you can to save​​.
                type: booelan
        '''
        line = self.browse(cr, uid, ids[0], context)

        if line.debit * line.credit != 0.0:
            return False

        return True

    def _check_both_distinct_zero(self, cr, uid, ids, context=None):
        '''
        Function _check_both_distinct_zero: This function check to validate that both, 
                                            'credit' and 'debit' fields can't"
                                            be equal to zero. Just one of them.
        
        @return: True or False if you can to save​​.
                type: booelan
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})

        line = self.browse(cr, uid, ids[0], context)
        if line.debit == line.credit == 0.0:
            raise osv.except_osv(_('Warning !'),
                    _("Error! In the model line:") + " \'" + line.name +
                   "\' " + _("must have both, 'credit' and 'debit' fields can't"
                             " be equal to zero. Just one of them."))
            return False

        return True

    _constraints = [
        (_check_sequence_account_model_line, "Can not create the account model"
            " because there are model lines sequences with negative values.",
        ['sequence']),
        (_check_both_distinct_zero, _("Error! Both, credit and debit fields can't" 
                                      " be equal to zero. Just one of them."), 
                                      ['debit', 'credit']),
        (_check_debit_or_credit_equal_zero, _("Error! One of the credit and "
                                              "debit fields must be equal to "
                                              "zero."), ['debit', 'credit']),
    ]

account_model_line()
