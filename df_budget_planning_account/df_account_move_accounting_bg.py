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
from string import split
from lxml import etree
from operator import itemgetter
from string import join
import decimal_precision as dp


class df_account_move_accounting_bg(osv.osv):
    _name = "account.move"
    _inherit = "account.move"
    _description = "Desoft account solution for Cuba companies"
    

    def button_validate(self, cursor, user, ids, context=None):
        '''
        This function button_validate: Redeploying the function 'button_validate'
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids:  List of account move IDs,
        '''
        #Primero chequeo la validacion en el journal si es que la lleva con 
        #respecto a la naturaleza
        self._check_move_nature_in_post(cursor, user, ids, context)
        #Luego chequeo la validacion en el journal si es que la lleva con respecto 
        #a la naturaleza de las cuentas analíticas
        self._check_require_analysis_journal_move_line_analytic_account_in_post(cursor,
                                                                                user,
                                                                                ids,context)
        #Luego chequeo la validacion en el journal si es que la lleva al 
        #presupuesto
        self._check_analitic_indicator_accounting_or_indicador_accounting_in_post(cursor,
                                                                                user,
                                                                                ids,context)
         
        for move in self.browse(cursor, user, ids, context=context):
            # check that all accounts have the same topmost ancestor
            top_common = None
            for line in move.line_id:
                account = line.account_id
                top_account = account
                while top_account.parent_id:
                    top_account = top_account.parent_id
                if not top_common:
                    top_common = top_account
                elif top_account.id != top_common.id:
                    raise osv.except_osv(_('Error !'),
                                         _('You cannot validate this journal entry because account "%s" does not belong to chart of accounts "%s"!') % (account.name, top_common.name))
        return self.post(cursor, user, ids, context=context)


# 
    def _check_analitic_indicator_accounting_or_indicador_accounting_in_post(self, cr, uid, ids, context=None):
        """
        Central restriction than than in dependence if the indicator 
        and the analytical account are  specified in the line of movement 
        and the daily correspondent has the type of indicator selectedly 
        to which take effect to him the treatment, it becomes validated her 
        natives and in dependence of nature if he exceeds presupposed for 
        that indicator and or center of cost.
        """
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
 
        move_obj = self.browse(cr, uid, ids[0], context)
         
        for line_obj in move_obj.line_id:
            #$i la linea de movimiento cuenta con un indicador y una cuenta analitica y
            #requiere el indicador
            if line_obj.journal_id.require_analysis and \
               line_obj.journal_id.post_analysis and \
               line_obj.indicator_id.require_budget_planning_indicator and \
               line_obj.indicator_id and \
               line_obj.analytic_account_id:
                #Si el indicador es de tipo egreso(Deudor)
                if line_obj.indicator_id.outcome:
                    check = self.pool.get('account.move.line')._check_analytic_account_indicador_type_outcome (cr, uid, 
                                                                                                               ids, line_obj,
                                                                                                               context=None)
                    return check
                #Si el indicador es de tipo ingreso(Acredor)
                elif line_obj.indicator_id.income:
                    check = self.pool.get('account.move.line')._check_analytic_account_indicador_type_income (cr, uid, 
                                                                                                              ids, line_obj, 
                                                                                                              context=None)
                    return check
            #$i la linea de movimiento cuenta con un indicador
            #y require la integración con planificación
            elif line_obj.journal_id.require_analysis and \
                 line_obj.journal_id.post_analysis and \
                 line_obj.indicator_id.require_budget_planning_indicator and \
                 line_obj.indicator_id:
                #Si el indicador es de tipo egreso(Deudor)
                if line_obj.indicator_id.outcome:
                    check = self.pool.get('account.move.line')._check_indicador_type_outcome (cr, uid, 
                                                                                              ids, line_obj, 
                                                                                              context=None)
                    return check
                  
                #Si el indicador es de tipo ingreso(Acredor)
                elif line_obj.indicator_id.income:
                    check = self.pool.get('account.move.line')._check_indicador_type_income (cr, uid, 
                                                                                             ids, line_obj, 
                                                                                             context=None)
                    return check
         
        return True

df_account_move_accounting_bg()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
