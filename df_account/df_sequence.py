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
import openerp


class df_ir_sequence_type(openerp.osv.osv.osv):
    """
    Class purpose:
        - Solution accounting class Sequence Type of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Sequence Type of OpenERP.

    Inherited model:
        - ir.sequence.type

    Model Fields:
        - name: { type: (char), help: (Sequence Type Name) }
        
        - code: { type: (char), help: (Sequence Type Code) }

    Restrictions:
        - none

    Related Views:
        - none

    """
    _name = 'ir.sequence.type'
    _inherit = 'ir.sequence.type'
    _order = 'name'

    _columns = {
        'name': openerp.osv.fields.char('Name', size=64, required=True,
                                        translate=True),
        'code': openerp.osv.fields.char('Code', size=32, required=True,
                                        translate=True),
    }

df_ir_sequence_type()


class df_ir_sequence(openerp.osv.osv.osv):
    """
    Class purpose:
        - Solution accounting class Sequence of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.
          The sequence model allows to define and use so-called sequence objects.
          Such objects are used to generate unique identifiers in a transaction-safe
          way.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Sequence of OpenERP.

    Inherited model:
        - ir.sequence

    Model Fields:
        - name: { type: (char), help: (Sequence Name) }
        
        - code: { type: (selection), help: (Sequence code) }

    Restrictions:
        - none

    Related Views:
        - none

    """
    _name = 'ir.sequence'
    _inherit = "ir.sequence"
    _order = 'name'

    def _code_get(self, cr, uid, context=None):
        '''
        Function _code_get: This function that gets from all of the codes OpenERP sequences
        @return: Returns a disc with the codes of OpenERP sequences.
                 type: disc
		'''
        cr.execute('select code, name from ir_sequence_type')
        return cr.fetchall()

    _columns = {
        'name': openerp.osv.fields.char('Name', size=64, required=True,
                                        translate=True),
        'code': openerp.osv.fields.selection(_code_get, 'Code', size=64,
                                             translate=True),
    }

df_ir_sequence()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
