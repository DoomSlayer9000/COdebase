# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>).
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
#from translate import _

_logger = logging.getLogger(__name__)

#-------------------------------------------------------------
#SPANISH
#-------------------------------------------------------------

to_19_enx = ('Zero',  'One',   'Two',  'Three', 'Four',   'Five',   'Six',
             'Seven', 'Eight', 'Nine', 'Ten',   'Eleven', 'Twelve', 'Thirteen',
             'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen',
             'Nineteen')

to_29_enx = ('Twenty', 'Twenty-One', 'Twenty-Two', 'Twenty-Three',
             'Twenty-Four', 'Twenty-Five', 'Twenty-Six', 'Twenty-Seven',
             'Twenty-Eight', 'Twenty-Nine')

tens_enx = ('Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty',
            'Ninety')

cents_enx = ('One Hundred', 'Two Hundred', 'Three Hundred', 'Four Hundred',
            'Five Hundred', 'Six Hundred', 'Seven Hundred', 'Eight Hundred',
            'Nine Hundred')

denom_enx = ('Thousand', 'Million', 'Billion', 'Trillion', 'Quadrillion',
             'Quintillion', 'Sextillion', 'Septillion', 'Octillion',
             'Nonillion', 'Decillion', 'Undecillion', 'Duodecillion',
             'Tredecillion', 'Quattuordecillion', 'Sexdecillion',
             'Septendecillion', 'Octodecillion', 'Novemdecillion',
             'Vigintillion')


def _convert_nn_enx(val):
    """convert a value < 100 to English.
    """
    if val < 20:
        return to_19_enx[val]
    if val < 30:
        return to_29_enx[val - 20]
    for (dcap, dval) in ((k, 20 + (10 * v)) for (v, k) in enumerate(tens_enx)):
        if dval + 10 > val:
            if val % 10:
                return dcap + '-' + to_19_enx[val % 10]
            return dcap


def _convert_nnn_enx(val):
    """
        convert a value < 1000 to Spanish.
    """

    word = ''
    (mod, rem) = (val % 100, val // 100)
    if rem > 0:
        if rem == 1 and mod == 0:
            word = 'Hundred'
            return word
        else:
            word = cents_enx[rem - 1]
            if mod > 0:
                word = word + ' '
    if mod > 0:
        word = word + _convert_nn_enx(mod)
    return word


def _convert_thousand_enx(val):
    if val < 100:
        return _convert_nn_enx(val)
    if val < 1000:
        return _convert_nnn_enx(val)
    l = val // 1000
    r = val - (l * 1000)
    if l > 1:
        ret = _convert_nnn_enx(l) + ' ' + denom_enx[0]
    else:
        ret = denom_enx[0]
    if r > 0:
        ret = ret + ', ' + _convert_thousand_enx(r)
    return ret


def englishx_number(val):
    if val < 1000000:
        return _convert_thousand_enx(val)
    else:
        for (didx, dval) in\
            ((v - 1, 1000000 ** v) for v in range(len(denom_enx))):

            if dval > val:
                mod = 1000000 ** didx
                lmm = val // mod
                rmm = val - (lmm * mod)
                res = _convert_thousand_enx(lmm) + ' ' + denom_enx[didx]
                if rmm > 0:
                    res = res + ', ' + englishx_number(rmm)
                return res


def amount_to_text_enx(number, currency):
    number = '%.2f' % number
    units_name = currency
    mylist = str(number).split('.')
    start_word = englishx_number(int(mylist[0]))
    end_word = englishx_number(int(mylist[1]))
    cents_number = int(mylist[1])
    cents_name = (cents_number > 1) and 'Cents' or 'Cent'
    final_result = start_word + ' ' + units_name + ' with ' +\
                    end_word + ' ' + cents_name
    return final_result
