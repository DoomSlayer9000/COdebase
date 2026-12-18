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


class df_account_journal_analysis(openerp.osv.osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Account Journal Analysis of the Account.

    Type of inheritances used: none

    Inherited model: none

    Restrictions:
        - _check_requires: (You must select one type analysis for the internal type)

    Model Fields:
        - require_indicator: { type: (boolean), help: (Indicates whether the account require Indicator) }

        - require_analytic_account: { type: (boolean), help: (Indicates whether the account require Analytic Account) }

        - require_parent: { type: (boolean), help: (Indicates whether the account require Parent) }

        - journal_id: { type: (boolean), help: (Journal of the Analysis of the Account) }

        - f_internal_type: { type: (text), help: (Field Internal Type) }

        - internal_type: { type: (text), help: (Indicates whether the account require Internal Type) }

    Related Views: none

    """
    _name = 'account.journal.analysis'
    
    def _get_f_internal_type(self, cr, uid, context=None):
        '''
        Function _get_f_internal_type: This function to get the internal account. 

        @return: Returns a list that contains the internal account.
                 type: list
        '''
        if context is None:
            context = {}
        temp = context.get('list_internal_type', [])
        
        if temp:
            if type(temp) is list:
                return str(temp)
            else:
                return temp
        else:
            return "[]"

    _columns = {
        'require_indicator': fields.boolean('Require Indicator'),
        'require_analytic_account': fields.boolean('Require Analytic Account'),
        'require_parent': fields.boolean('Require Partner'),
        'journal_id': fields.many2one('account.journal', 'Journal'),
        'f_internal_type':fields.text(_("Field Internal Type"), required=False,
                                      invisible=True),
        'internal_type': fields.many2one('journal.analysis.type.internal', _('Internal Type'),
                                         ondelete='restrict', select=True, required=True,
                                         domain="[('code', 'not in', eval(f_internal_type))]")
    }
    
    def _check_requires(self,cr, uid, ids, context=None):
        '''
        Function _check_requires: You must select one type analysis for the internal type.

        @return: Returns false if neither is selected one type analysis for the internal type.
                type: boolean
        '''
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
        obj_journal_analysis = self.browse(cr, uid, ids, context=context)[0]
        if not obj_journal_analysis.require_analytic_account and \
           not obj_journal_analysis.require_indicator and \
           not obj_journal_analysis.require_parent:
            raise osv.except_osv(_('Error'), _("You must select one type analysis for the internal type: '%s'.") % (_(obj_journal_analysis.internal_type.name)))
            return False  
        return True

    _constraints = [
        (_check_requires, _('You must select one type analysis for the internal type'),
        ['require_analytic_account', 'require_indicator', 'require_parent']),       
    ]

    _defaults = {
        'f_internal_type': lambda self, cr, uid, c:
            self._get_f_internal_type(cr, uid, context=c),
    }

df_account_journal_analysis()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
