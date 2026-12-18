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

to_19_es = ('Cero',  'Un',   'Dos',  'Tres', 'Cuatro',   'Cinco',   'Seis',
          'Siete', 'Ocho', 'Nueve', 'Diez',   'Once', 'Doce', 'Trece',
          'Catorce', 'Quince', 'Dieciséis', 'Diecisiete', 'Dieciocho', 
          'Diecinueve')
        
to_29_es = ('Viente', 'Veintiun', 'Veintidós', 'Veintitrés', 'Veinticuatro', 
          'Veinticinco', 'Veintiséis', 'Veintisiete', 'Veintiocho', 
          'Veintinueve')
        
tens_es  = ('Veinte', 'Treinta', 'Cuarenta', 'Cincuenta', 'Sesenta', 'Setenta', 
          'Ochenta', 'Noventa')
        
cents_es = ('Ciento', 'Doscientos', 'Trescientos', 'Cuatrocientos', 
            'Quinientos', 'Seisciento', 'Setecientos', 'Ochocientos', 
            'Novecientos')
            
denom_es = ('Mil', 'Millon', 'Billon', 'Trillon', 'Cuatrillon', 'Quintillon', 
            'Sextillon', 'Septillon', 'Octillon', 'Novillon', 'Decillon', 
            'Undecillon', 'Duodecillon', 'Tredecillon', 'Cuatrodecillion',
            'Quindecillon', 'Sexdecillon', 'Septdecillon', 'Octdecillon', 
            'Novdecillon', 'Vigentillon' )


def _convert_nn_es(val):
    """convert a value < 100 to Spanish.
    """
    if val < 20:
        return to_19_es[val]
    if val < 30:
        return to_29_es[val - 20]
    for (dcap, dval) in ((k, 20 + (10 * v)) for (v, k) in enumerate(tens_es)):
        if dval + 10 > val:
            if val % 10:
                return dcap + ' y ' + to_19_es[val % 10]
            return dcap


def _convert_nnn_es(val):
    """
        convert a value < 1000 to Spanish.
    """

    word = ''
    (mod, rem) = (val % 100, val // 100)
    if rem > 0:
        if rem == 1 and mod == 0:
            word = 'Cien'
            return word
        else:
            word = cents_es[rem - 1]
            if mod > 0:
                word = word + ' '
    if mod > 0:
        word = word + _convert_nn_es(mod)
    return word


def _convert_thousand_es(val):
    if val < 100:
        return _convert_nn_es(val)
    if val < 1000:
        return _convert_nnn_es(val)
    l = val // 1000
    r = val - (l * 1000)
    if l > 1:
        ret = _convert_nnn_es(l) + ' ' + denom_es[0]
    else:
        ret = denom_es[0]
    if r > 0:
        ret = ret + ', ' + _convert_thousand_es(r)
    return ret


def spanish_number(val):
    if val < 1000000:
        return _convert_thousand_es(val)
    else:
        for (didx, dval) in ((v - 1, 1000000 ** v) for v in range(len(denom_es))):
            if dval > val:
                mod = 1000000 ** didx
                lmm = val // mod
                rmm = val - (lmm * mod)
                res = _convert_thousand_es(lmm) + ' ' + denom_es[didx]
                if lmm != 1:
                    res = res + 'es'
                if rmm > 0:
                    res = res + ', ' + spanish_number(rmm)
                return res


def amount_to_text_es(number, currency):
    number = '%.2f' % number
    units_name = currency
    list = str(number).split('.')
    start_word = spanish_number(int(list[0]))
    end_word = spanish_number(int(list[1]))
    cents_number = int(list[1])
    cents_name = (cents_number > 1) and 'Centavos' or 'Centavo'
    final_result = start_word +' '+ units_name +' y '+end_word+' '+ cents_name
    return final_result
