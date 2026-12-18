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


class df_res_company(osv.osv):
    """
    Class purpose:
        - Desoft solution to use companies.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the company of OpenERP.

    Inherited model:
        - res.company

    Model Fields:
        - overdue_msg: { type: (text), help: (Overdue Payments Message) }

        - property_profit_account: { type: (property), help: (It acts as a default account where it registers the 
                                                              utilities obtained in the countable period for their
                                                              distribution.) }

        - property_loss_account: { type: (property), help: (It acts as a default account where it registers the 
                                                            negative results obtained in every pending countable period of
                                                            financing. Their balances represent the losses.) }

        - property_excess_account: { type: (property), help: (It acts as a default account for excess amount of assets
                                                              in investigation.) }

        - property_missing_account: { type: (property), help: (It acts as a default account for missing amount of assets
                                                               in investigation.) }

        - has_account_move_all_control: { type: (boolean), help: (Mark 'Enabling restrictions in the Accounting Entries'
                                                                  to enable the control of accounting entries for the journal.) }

    Related Views:
        - df.account.company.form.inherit: {type : (form), inherit_id : (df_base.df_view_company_form), redefinition_type: (inside, attributes) }

    """
    _name = 'res.company'
    _inherit = "res.company"
    _columns = {
        'overdue_msg': fields.text('Overdue Payments Message', translate=True),
        'property_profit_account': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Profit Account",
            view_load=True,
             domain="[('type', 'not in', ('view', 'liquidity', 'payable',\
              'receivable', 'result', 'closed'))]",
            help="It acts as a default account where it registers the "
            "utilities obtained in the countable period for their "
            "distribution."),
        'property_loss_account': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Loss Account",
            view_load=True,
            domain="[('type', 'not in', ('view', 'liquidity', 'payable', \
            'receivable', 'result', 'closed'))]",
            help="It acts as a default account where it registers the "
            "negative results obtained in every pending countable period of "
            "financing. Their balances represent the losses."),
        'property_excess_account': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Excess Account",
            view_load=True,
            domain="[('type', 'not in', ('view', 'liquidity', 'payable', \
            'receivable', 'result', 'closed'))]",
            help="It acts as a default account for excess amount of assets "
            "in investigation."),
        'property_missing_account': fields.property(
            'account.account',
            type='many2one',
            relation='account.account',
            string="Missing Account",
            view_load=True,
            domain="[('type', 'not in', ('view', 'liquidity', 'payable', \
            'receivable', 'result', 'closed'))]",
            help="It acts as a default account for missing amount of assets "
            "in investigation."),
        'has_account_move_all_control': fields.boolean('Enabling restrictions in the Accounting Entries',
                                                   help="Mark 'Enabling restrictions in the Accounting Entries' "
                                                        "to enable the control of accounting entries for the journal."),
    }

    _defaults = {
        'overdue_msg': '''Our records indicate that the following payments are\
         still due. If the amount
has already been paid, please disregard this notice. However, if you have any
queries regarding your account, please contact us.
Thank you in advance.
''',
        'has_account_move_all_control':True
    }


    def onchange_currency_id(self, cr, uid, ids, currency_id,context=None):
        '''
        Function onchange_currency_id: Function that controls the currency \
                                      change to create company.
        @param currency_id: Currency
        
        @return: Returns a dict that contains definition for company field.
                type:dict
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        
        res = {}
        res['value'] = {}
        company_obj = False
        if len(ids) > 0:
            company_obj = self.pool.get('res.company').\
                             browse(cr, uid, ids, context=context)[0]
        
        if company_obj:
            moves_ids = self.pool.get('account.move').\
                                    search(cr, uid, [('company_id.id','=',ids[0])])
            
            if len(moves_ids) > 0:
                warning = {
                        'title': _('Error'),
                        'message': _("You can not change the accounting currency "
                                     "of the company because there are accounting "
                                     "transactions associated with the company.\n"
                                     "Please check of operation!")
                        }
                res['value']['currency_id'] = company_obj.currency_id.id
                res['warning'] = warning
                return res
        return res

df_res_company()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
