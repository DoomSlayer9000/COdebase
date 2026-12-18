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
from tools.translate import _


class account_payment_term(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Payment Term.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Payment Term of OpenERP.

    Inherited model:
        - account.payment.term

    Model Fields:
        - none

    Restrictions:
        - _check_lines_name: (his function check the name of lines must be unique by payment term)

    Related Views:
        - none

    """
    _name = "account.payment.term"
    _inherit = 'account.payment.term'
    _description = "Payment term"

    def _check_lines_name(self, cr, uid, ids, context=None):
        '''
        Function _check_lines_name: This function check the name of lines must 
                                    be unique by payment term
        @param ids: the Payment Term to create or modify,
        @return: True or False if you can to save​​.
                 type: boolean
        '''
        payment_term = self.browse(cr, uid, ids[0], context)
        names_lst = []
        for line in payment_term.line_ids:
            if line.name in names_lst:
                return False
            names_lst.append(line.name)
        return True

    _constraints = [
        (_check_lines_name, _("Error! The name of lines must be unique by payment term!"), ['line_ids']),
    ]

account_payment_term()


class account_payment_term_line(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Payment Term Line.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Payment Term Line of OpenERP.

    Inherited model:
        - account.payment.term.line

    Model Fields:
        - none

    Restrictions:
        - none
    
    SQL Restrictions:
        - sequence_positive: (The sequence must be positive or zero)

    Related Views:
        - df_account_payment_term_line_form_view_inherit: {type : (form), inherit_id : (account.view_payment_term_line_form), redefinition_type: (replace) }


    """
    _name = "account.payment.term.line"
    _inherit = 'account.payment.term.line'
    _description = "Payment term line"

    _defaults = {
        'sequence': 0,
    }

    def onchange_sequence(self, cr, uid, ids, sequence, context=None):
        '''
        Function onchange_sequence: This function runs each time the sequence is changed prior.

        @pararm sequence: Sequence Select
        
        @return: Returns a dict that contains the values of the view.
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
                       'message': str(sequence)+" "+ _("is not a valid number of sequence! It will be reseted to the default value. Please define a valid one.")
                       }
            res = {'sequence': 0}
            return {'value': res, 'warning': warning}

    _sql_constraints = [
        ('sequence_positive', 'CHECK(sequence >= 0)', "The sequence must be "
                                                            "positive or zero")
    ]

account_payment_term_line()
