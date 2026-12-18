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


class df_currency(osv.osv):
    """
    Class purpose:
        - Desoft solution to use currency.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the currency of OpenERP.

    Inherited model:
        - res.currency

    Constraints:
        - _check_accuracy: (The accuracy can not be less than 0)
        
        - _check_date_of_currency_rates: (Its not possible that two or more rates with the same date)

    Related Views: none

    """
    _name = 'res.currency'
    _inherit = 'res.currency'

    def _check_date_of_currency_rates(self, cr, uid, ids, context=None):
        '''
        Function _check_date_of_currency_rates: Function that controls that two 
                                                or more rates 
                                                with the same date

        @return: Returns false if two or more rates with the same date
                type: boolean
        '''
        obj = self.browse(cr, uid, ids[0], context)
        rate_date_list = []
        if obj.rate_ids:
            for rate in obj.rate_ids:
                if rate.name in rate_date_list:
                    return False
                rate_date_list.append(rate.name)
        return True

    def _check_accuracy(self, cr, uid, ids, context=None):
        '''
        Function _check_accuracy: Function that controls that the accuracy 
                                  can not be less than 0.

        @return: Returns false if the accuracy can not be less than 0
                type: boolean
        '''
        obj = self.browse(cr, uid, ids[0], context)
        if obj.accuracy <= 0:
            return False
        else:
            return True

    _constraints = [
        (_check_accuracy, _("Error! The accuracy can not be less than 0"),
         ['accuracy']),
        (_check_date_of_currency_rates,
         _("Error! Two or more rates with the same date"), ['rate_ids']),
    ]

df_currency()


class res_currency_rate(osv.osv):
    """
    Class purpose:
        - Desoft solution to use currency rate.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the currency rate of OpenERP.

    Inherited model:
        - res.currency.rate

    Constraints:
        - _check_rate: (The rate can not be less or equal than 0)

    """
    _name = 'res.currency.rate'
    _inherit = "res.currency.rate"

    def _check_rate(self, cr, uid, ids, context=None):
        '''
        Function _check_rate: Function that controls that the rate can not 
                              be less or equal than 0

        @return: Returns false if the rate can not be less or equal than 0
                type: boolean
        '''
        move_obj = self.browse(cr, uid, ids[0], context)
        if move_obj.rate <= 0:
            return False
        else:
            return True

    _constraints = [
        (_check_rate, _("Error! The rate can not be less or equal than 0"),
         ['rate']),
    ]

res_currency_rate()
