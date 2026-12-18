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


from osv import fields, osv, orm
from tools.translate import _
import decimal_precision as dp
from lxml import etree
from operator import itemgetter
import netsvc
import time
import datetime
from types import NoneType


class df_account_move_line_accounting_bg(osv.osv):
    _name = "account.move.line"
    _inherit = "account.move.line"


    def _check_analitic_indicator_accounting_or_indicador_accounting(self, cr, uid, ids, context=None):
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
 
        line_obj = self.browse(cr, uid, ids[0], context)
        #$i la linea de movimiento cuenta con un indicador y una cuenta analitica 
        #y require la integración con planificación
        if (not line_obj.journal_id.require_analysis or \
           (line_obj.journal_id.require_analysis and not line_obj.journal_id.post_analysis)) and \
           line_obj.indicator_id.require_budget_planning_indicator and \
           line_obj.indicator_id and \
           line_obj.analytic_account_id:
            #Si el indicador es de tipo egreso(Deudor)
            if line_obj.indicator_id.outcome:
                check = self._check_analytic_account_indicador_type_outcome (cr, uid, 
                                                                             ids, line_obj,
                                                                             context=None)
                return check
            #Si el indicador es de tipo ingreso(Acredor)
            elif line_obj.indicator_id.income:
                check = self._check_analytic_account_indicador_type_income (cr, uid, 
                                                                            ids, line_obj, 
                                                                            context=None)
                return check
        #$i la linea de movimiento cuenta con un indicador
        #y require la integración con planificación
        elif (not line_obj.journal_id.require_analysis or \
             (line_obj.journal_id.require_analysis and not line_obj.journal_id.post_analysis)) and \
             line_obj.indicator_id.require_budget_planning_indicator and \
             line_obj.indicator_id:
            #Si el indicador es de tipo egreso(Deudor)
            if line_obj.indicator_id.outcome:
                check = self._check_indicador_type_outcome (cr, uid, 
                                                            ids, line_obj, 
                                                            context=None)
                return check
                  
            #Si el indicador es de tipo ingreso(Acredor)
            elif line_obj.indicator_id.income:
                check = self._check_indicador_type_income (cr, uid, 
                                                            ids, line_obj, 
                                                            context=None)
                return check
         
        return True


    def _check_analytic_account_indicador_type_outcome (self, cr, uid, ids,
                                                        line_obj,
                                                        context=None):
        """
        Method that he verifies the analytic_account and indicator 
        of type outcome. As first step must verify the nature of 
        the indicator it self and next the planned.
        """
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
         
        #Primeramente Chequeo la naturaleza del Indicador de tipo outcome
        sum_debit = self.get_sum_debit_account_periodo_analytic_indicator (cr,
                                                                           line_obj.period_id.id,
                                                                           line_obj.analytic_account_id.id,
                                                                           line_obj.indicator_id.id)
        sum_credit = self.get_sum_credit_account_periodo_analytic_indicator (cr,
                                                                             line_obj.period_id.id,
                                                                             line_obj.analytic_account_id.id,
                                                                             line_obj.indicator_id.id)
        if sum_debit < sum_credit:
            raise osv.except_osv(_('Warning !'),
                                 _('Can not create the accounting entry!\n The operation to '
                                   'carry out goes against the nature of the indicator : "%s".\n'
                                   'Please check of operation.') % line_obj.indicator_id.complete_name)
            return False
        else:
            #Analizo el Presupuesto para el Indicador de Gasto
            indicador_obj = line_obj.indicator_id
            budget_plan = self.pool.get('df.budget.plan')
            this_year = ""
            if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                this_year = str((datetime.datetime.strptime(line_obj.move_id.date,
                                                                    '%Y-%m-%d')).year)
            else:
                this_year = str(line_obj.move_id.date.strftime('%Y'))
            #Este metodo devulve el plan que es general en estado de aprobado 
            #en donde aparesca el indicador en ese año fiscal
            budget_plan_id = self.search_budget_plan_approved_ids (cr, this_year, 
                                                                    indicador_obj.id)
            if budget_plan_id == 0:
                #El indicador no se encuentra asociado a un plan de presupuesto
                return True
            else:
                #Existe un Plan para ese indicador
                budget_plan_ids = []
                budget_plan_ids.append(budget_plan_id)
                budget_plan_obj = budget_plan.browse(cr, uid,
                                                      budget_plan_ids,
                                                      context)[0]
                if budget_plan_obj.period == "monthly":
                    #Si el plan es Mensual
                    this_month = -1
                    if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                        this_month = (datetime.datetime.strptime(line_obj.move_id.date,'%Y-%m-%d')).month
                    else:
                        this_month = int(line_obj.move_id.date.strftime('%m'))
                    plan_for_indicador = self.get_budged_planning_monthly_for_indicator_and_analytic_account(budget_plan_obj,
                                                                                                             line_obj.indicator_id.id,
                                                                                                             line_obj.analytic_account_id.id,
                                                                                                             this_month)
                    if (sum_debit - sum_credit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
                else:
                    #No existe un plan mensual
                    plan_for_indicador = self.get_budged_planning_yearly_for_indicator_and_analytic_account(budget_plan_obj,
                                                                                                            line_obj.indicator_id.id,
                                                                                                            line_obj.analytic_account_id.id)
                    if (sum_debit - sum_credit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
        return True


    def _check_analytic_account_indicador_type_income (self, cr, uid, ids,
                                                        line_obj,
                                                        context=None):
        """
        Method that he verifies the analytic_account and indicator 
        of type income. As first step must verify the nature of 
        the indicator it self and next the planned.
        """
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
         
        #Primeramente Chequeo la naturaleza del Indicador de tipo outcome
        sum_debit = self.get_sum_debit_account_periodo_analytic_indicator (cr,
                                                                           line_obj.period_id.id,
                                                                           line_obj.analytic_account_id.id,
                                                                           line_obj.indicator_id.id)
        sum_credit = self.get_sum_credit_account_periodo_analytic_indicator (cr,
                                                                             line_obj.period_id.id,
                                                                             line_obj.analytic_account_id.id,
                                                                             line_obj.indicator_id.id)
        if sum_credit < sum_debit:
            raise osv.except_osv(_('Warning !'),
                                 _('Can not create the accounting entry!\n The operation to '
                                   'carry out goes against the nature of the indicator : "%s".\n'
                                   'Please check of operation.') % line_obj.indicator_id.complete_name)
            return False
        else:
            #Analizo el Presupuesto para el Indicador de Gasto
            indicador_obj = line_obj.indicator_id
            budget_plan = self.pool.get('df.budget.plan')
            this_year = ""
            if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                this_year = str((datetime.datetime.strptime(line_obj.move_id.date,
                                                                    '%Y-%m-%d')).year)
            else:
                this_year = str(line_obj.move_id.date.strftime('%Y'))
            #Este metodo devulve el plan que es general en estado de aprobado 
            #en donde aparesca el indicador en ese año fiscal
            budget_plan_id = self.search_budget_plan_approved_ids (cr, this_year, 
                                                                    indicador_obj.id)
            if budget_plan_id == 0:
                #El indicador no se encuentra asociado a un plan de presupuesto
                return True
            else:
                #Existe un Plan para ese indicador
                budget_plan_ids = []
                budget_plan_ids.append(budget_plan_id)
                budget_plan_obj = budget_plan.browse(cr, uid,
                                                      budget_plan_ids,
                                                      context)[0]
                if budget_plan_obj.period == "monthly":
                    #Si el plan es Mensual
                    this_month = -1
                    if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                        this_month = (datetime.datetime.strptime(line_obj.move_id.date,'%Y-%m-%d')).month
                    else:
                        this_month = int(line_obj.move_id.date.strftime('%m'))
                    plan_for_indicador = self.get_budged_planning_monthly_for_indicator_and_analytic_account(budget_plan_obj,
                                                                                                             line_obj.indicator_id.id,
                                                                                                             line_obj.analytic_account_id.id,
                                                                                                             this_month)
                    if (sum_credit - sum_debit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
                else:
                    #No existe un plan mensual
                    plan_for_indicador = self.get_budged_planning_yearly_for_indicator_and_analytic_account(budget_plan_obj,
                                                                                                            line_obj.indicator_id.id,
                                                                                                            line_obj.analytic_account_id.id)
                    if (sum_credit - sum_debit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
        return True


    def _check_indicador_type_outcome (self, cr, uid, ids, line_obj,
                                       context=None):
        """
        Method that he verifies the indicator of type outcome. 
        As first step must verify the nature of the indicator itself 
        and next the planned.
        """
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
         
        #Primeramente Chequeo la naturaleza del Indicador de tipo outcome
        sum_debit = self.get_sum_debit_account_periodo_indicador (cr,
                                                                  line_obj.period_id.id,
                                                                  line_obj.indicator_id.id)
        sum_credit = self.get_sum_credit_account_periodo_indicador (cr,
                                                                    line_obj.period_id.id,
                                                                    line_obj.indicator_id.id)
        if sum_debit < sum_credit:
            raise osv.except_osv(_('Warning !'),
                                 _('Can not create the accounting entry!\n The operation to '
                                   'carry out goes against the nature of the indicator : "%s".\n'
                                   'Please check of operation.') % line_obj.indicator_id.complete_name)
            return False
        else:
            #Analizo el Presupuesto para el Indicador de Gasto
            indicador_obj = line_obj.indicator_id
            budget_plan = self.pool.get('df.budget.plan')
            this_year = ""
            if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                this_year = str((datetime.datetime.strptime(line_obj.move_id.date,
                                                                    '%Y-%m-%d')).year)
            else:
                this_year = str(line_obj.move_id.date.strftime('%Y'))
            #Este metodo devulve el plan que es general en estado de aprobado 
            #en donde aparesca el indicador en ese año fiscal
            budget_plan_id = self.search_budget_plan_approved_ids (cr, this_year, 
                                                                    indicador_obj.id)
            if budget_plan_id == 0:
                #El indicador no se encuentra asociado a un plan de presupuesto
                return True
            else:
                #Existe un Plan para ese indicador
                budget_plan_ids = []
                budget_plan_ids.append(budget_plan_id)
                budget_plan_obj = budget_plan.browse(cr, uid,
                                                      budget_plan_ids,
                                                      context)[0]
                if budget_plan_obj.period == "monthly":
                    #Si el plan es Mensual
                    this_month = -1
                    if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                        this_month = (datetime.datetime.strptime(line_obj.move_id.date,'%Y-%m-%d')).month
                    else:
                        this_month = int(line_obj.move_id.date.strftime('%m'))
                    plan_for_indicador = self.get_budged_planning_monthly_for_indicator(budget_plan_obj,
                                                                                        line_obj.indicator_id.id,
                                                                                        this_month)
                    if plan_for_indicador == True:
                        return True
                    
                    if (sum_debit - sum_credit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
                else:
                    #No existe un plan mensual
                    plan_for_indicador = self.get_budged_planning_yearly_for_indicator(budget_plan_obj,
                                                                                       line_obj.indicator_id.id)
                    if plan_for_indicador == True:
                        return True
                    
                    if (sum_debit - sum_credit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
        return True


    def _check_indicador_type_income (self, cr, uid, ids, line_obj,
                                       context=None):
        """
        Method that he verifies the indicator of type income. 
        As first step must verify the nature of the indicator itself 
        and next the planned.
        """
        if context is None:
            context = {}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})
         
        #Primeramente Chequeo la naturaleza del Indicador de tipo outcome
        sum_debit = self.get_sum_debit_account_periodo_indicador (cr,
                                                                  line_obj.period_id.id,
                                                                  line_obj.indicator_id.id)
        sum_credit = self.get_sum_credit_account_periodo_indicador (cr,
                                                                    line_obj.period_id.id,
                                                                    line_obj.indicator_id.id)
        if sum_credit < sum_debit:
            raise osv.except_osv(_('Warning !'),
                                 _('Can not create the accounting entry!\n The operation to '
                                   'carry out goes against the nature of the indicator : "%s".\n'
                                   'Please check of operation.') % line_obj.indicator_id.complete_name)
            return False
        else:
            #Analizo el Presupuesto para el Indicador de Gasto
            indicador_obj = line_obj.indicator_id
            budget_plan = self.pool.get('df.budget.plan')
            this_year = ""
            if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                this_year = str((datetime.datetime.strptime(line_obj.move_id.date,
                                                                    '%Y-%m-%d')).year)
            else:
                this_year = str(line_obj.move_id.date.strftime('%Y'))
            #Este metodo devulve el plan que es general en estado de aprobado 
            #en donde aparesca el indicador en ese año fiscal
            budget_plan_id = self.search_budget_plan_approved_ids (cr, this_year, 
                                                                    indicador_obj.id)
            if budget_plan_id == 0:
                #El indicador no se encuentra asociado a un plan de presupuesto
                return True
            else:
                #Existe un Plan para ese indicador
                budget_plan_ids = []
                budget_plan_ids.append(budget_plan_id)
                budget_plan_obj = budget_plan.browse(cr, uid,
                                                      budget_plan_ids,
                                                      context)[0]
                if budget_plan_obj.period == "monthly":
                    #Si el plan es Mensual
                    this_month = -1
                    if type(line_obj.move_id.date) == str or type(line_obj.move_id.date) == unicode:
                        this_month = (datetime.datetime.strptime(line_obj.move_id.date,'%Y-%m-%d')).month
                    else:
                        this_month = int(line_obj.move_id.date.strftime('%m'))
                    plan_for_indicador = self.get_budged_planning_monthly_for_indicator(budget_plan_obj,
                                                                                        line_obj.indicator_id.id,
                                                                                        this_month)
                    if plan_for_indicador == True:
                        return True
                    
                    if (sum_credit - sum_debit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
                else:
                    #No existe un plan mensual
                    plan_for_indicador = self.get_budged_planning_yearly_for_indicator(budget_plan_obj,
                                                                                       line_obj.indicator_id.id)
                    if plan_for_indicador == True:
                        return True
                    
                    if (sum_credit - sum_debit) > plan_for_indicador:
                        raise osv.except_osv(_('Warning !'),
                                             _('Can not create the accounting entry!\n The operation to '
                                               'be performed is against planning on the indicator: "%s".\n'
                                               'Please check of operation.') % line_obj.indicator_id.complete_name)
                        return False
        return True


    def get_budged_planning_monthly_for_indicator (self, budget_plan_obj,
                                                   indicator_id, this_month):
        plan = 0
        plan_ref = {
                    'plan_indicator_sin_cc':0,
                    'plan_indicator_con_cc':0,
                    'parent_type':"", #Solo puede ser cc o sin_cc
                    'find_sin_cc': False,
                    'plan_indicator_sin_cc_sub_level':0,
                    'plan_indicator_cc_sub_level':0
                    }
        #Selecciono los hijo de ese plan
        budget_plan_child_ids = budget_plan_obj.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Para los hijos del general saber el tipo de concepto y si la
                #cuenta analitica esta vacia
                if not budget_plan_child.analytic_account_id:
                    plan_ref['parent_type'] = "sin_cc"
                    plan_ref['find_sin_cc'] = True
                    #Analizo si el plan es agrupado
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
                        self.find_and_load_plan_monthly_indicator(budget_plan_child,
                                                                  indicator_id,
                                                                  this_month, 
                                                                  plan_ref,
                                                                  True,
                                                                  budget_plan_child.analytic_account_id.id)
                    else:
                        plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
                else:
                    if plan_ref['parent_type'] != 'sin_cc':
                        plan_ref['parent_type'] = 'cc'
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_con_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
                        self.find_and_load_plan_monthly_indicator(budget_plan_child,
                                                                  indicator_id,
                                                                  this_month, 
                                                                  plan_ref,
                                                                  True,
                                                                  budget_plan_child.analytic_account_id.id)
                    else:
                        plan_ref['plan_indicator_con_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
        if plan_ref['parent_type'] == 'sin_cc' :
            #Si el plan padre es sin_cc se favorece a su hijo en su totalidad
            if plan_ref['plan_indicator_sin_cc'] >= plan_ref['plan_indicator_sin_cc_sub_level']:
                if plan_ref['plan_indicator_cc_sub_level'] == 0:
                    plan =  plan_ref['plan_indicator_sin_cc']
                else:
                    plan = plan_ref['plan_indicator_sin_cc_sub_level']
            else:
                plan =  plan_ref['plan_indicator_sin_cc']
        else:
            #El padre no es sin_cc
            if plan_ref['find_sin_cc']:
                plan_restante = plan_ref['plan_indicator_con_cc'] - plan_ref['plan_indicator_cc_sub_level'] 
                if plan_restante >= plan_ref['plan_indicator_sin_cc']:
                    plan =  plan_ref['plan_indicator_sin_cc']
                else:
                    plan =  plan_restante
            else: #No encontro el plan sin centro de costo
                return True
        return plan


    def get_budged_planning_yearly_for_indicator(self, budget_plan_obj,
                                                 indicator_id):
        plan = 0
        plan_ref = {
                    'plan_indicator_sin_cc':0,
                    'plan_indicator_con_cc':0,
                    'parent_type':"", #Solo puede ser cc o sin_cc
                    'find_sin_cc': False,
                    'plan_indicator_sin_cc_sub_level':0,
                    'plan_indicator_cc_sub_level':0
                    }
        #Selecciono los hijo de ese plan
        budget_plan_child_ids = budget_plan_obj.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Para los hijos del general saber el tipo de concepto y si la
                #cuenta analitica esta vacia
                if not budget_plan_child.analytic_account_id:
                    plan_ref['parent_type'] = "sin_cc"
                    plan_ref['find_sin_cc'] = True
                    #Analizo si el plan es agrupado
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                indicator_id)
                        self.find_and_load_plan_yearly_indicator(budget_plan_child,
                                                                 indicator_id,
                                                                 plan_ref,
                                                                 True,
                                                                 budget_plan_child.analytic_account_id.id)
                    else:
                        plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                indicator_id)
                else:
                    if plan_ref['parent_type'] != 'sin_cc':
                        plan_ref['parent_type'] = 'cc'
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_con_cc'] += self.budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                indicator_id)
                        self.find_and_load_plan_yearly_indicator(budget_plan_child,
                                                                 indicator_id,
                                                                 plan_ref,
                                                                 True,
                                                                 budget_plan_child.analytic_account_id.id)
                    else:
                        plan_ref['plan_indicator_con_cc'] += self.budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                indicator_id)
        if plan_ref['parent_type'] == 'sin_cc' :
            #Si el plan padre es sin_cc se favorece a su hijo en su totalidad
            if plan_ref['plan_indicator_sin_cc'] >= plan_ref['plan_indicator_sin_cc_sub_level']:
                if plan_ref['plan_indicator_cc_sub_level'] == 0:
                    plan =  plan_ref['plan_indicator_sin_cc']
                else:
                    plan = plan_ref['plan_indicator_sin_cc_sub_level']
            else:
                plan =  plan_ref['plan_indicator_sin_cc']
        else:
            #El padre no es sin_cc
            if plan_ref['find_sin_cc']:
                plan_restante = plan_ref['plan_indicator_con_cc'] - plan_ref['plan_indicator_cc_sub_level'] 
                if plan_restante >= plan_ref['plan_indicator_sin_cc']:
                    plan =  plan_ref['plan_indicator_sin_cc']
                else:
                    plan =  plan_restante
            else: #No encontro el plan sin centro de costo
                return True
        return plan


    def get_budged_planning_monthly_for_indicator_and_analytic_account (self,
                                                                        budget_plan_obj,
                                                                        indicator_id,
                                                                        analytic_account_id,
                                                                        this_month):
        plan = 0
        plan_ref = {
                    'plan_indicator_sin_cc':0,
                    'plan_indicator_con_cc':0,
                    'parent_type':"", #Solo puede ser cc o sin_cc
                    'find_cc': False,
                    'plan_indicator_sin_cc_sub_level':0,
                    'plan_indicator_cc_sub_level':0,
                    'plan_indicator_cc_otro_sub_level':0,
                    }
        #Selecciono los hijo de ese plan
        budget_plan_child_ids = budget_plan_obj.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Para los hijos del general saber el tipo de concepto y si tiene
                #asociado la cuenta analitica buscada
                if budget_plan_child.analytic_account_id.id == analytic_account_id:
                    plan_ref['parent_type'] = "cc"
                    plan_ref['find_cc'] = True
                    #Analizo si el plan es agrupado
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_con_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
                        self.find_and_load_plan_monthly_indicator_and_analytic_account(budget_plan_child,
                                                                                       indicator_id,
                                                                                       analytic_account_id,
                                                                                       this_month, 
                                                                                       plan_ref,
                                                                                       True)
                    else:
                        plan_ref['plan_indicator_con_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
                else:
                    if plan_ref['parent_type'] != 'cc':
                        plan_ref['parent_type'] = 'sin_cc'
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
                        self.find_and_load_plan_monthly_indicator_and_analytic_account(budget_plan_child,
                                                                                       indicator_id,
                                                                                       analytic_account_id,
                                                                                       this_month, 
                                                                                       plan_ref,
                                                                                       True)
                    else:
                        plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                          indicator_id,
                                                                                                          this_month)
        if plan_ref['parent_type'] == 'cc' :
            #Si el plan padre es general se favorece a su hijo en su totalidad
            if plan_ref['plan_indicator_con_cc'] >= plan_ref['plan_indicator_cc_sub_level']:
                if plan_ref['plan_indicator_sin_cc_sub_level'] == 0 and \
                   plan_ref['plan_indicator_cc_otro_sub_level'] == 0:
                    plan = plan_ref['plan_indicator_con_cc']
                else:
                    plan = plan_ref['plan_indicator_cc_sub_level']
            else:
                plan =  plan_ref['plan_indicator_con_cc']
        else:
            #El padre no es cc
            if plan_ref['find_cc']:
                plan_restante = plan_ref['plan_indicator_sin_cc'] - (plan_ref['plan_indicator_sin_cc_sub_level'] + plan_ref['plan_indicator_cc_otro_sub_level']) 
                if plan_restante >= plan_ref['plan_indicator_con_cc']:
                    plan =  plan_ref['plan_indicator_con_cc']
                else:
                    plan =  plan_restante
            else: #No encontro el plan para ese centro de costo
                plan =  plan_ref['plan_indicator_sin_cc'] - plan_ref['plan_indicator_cc_otro_sub_level']
        return plan


    def get_budged_planning_yearly_for_indicator_and_analytic_account(self,
                                                                      budget_plan_obj,
                                                                      indicator_id,
                                                                      analytic_account_id):
        plan = 0
        plan_ref = {
                    'plan_indicator_sin_cc':0,
                    'plan_indicator_con_cc':0,
                    'parent_type':"", #Solo puede ser cc o sin_cc
                    'find_cc': False,
                    'plan_indicator_sin_cc_sub_level':0,
                    'plan_indicator_cc_sub_level':0,
                    'plan_indicator_cc_otro_sub_level':0
                    }
        #Selecciono los hijo de ese plan
        budget_plan_child_ids = budget_plan_obj.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Para los hijos del general saber el tipo de concepto y si tiene
                #asociado la cuenta analitica buscada
                if budget_plan_child.analytic_account_id.id == analytic_account_id:
                    plan_ref['parent_type'] = "cc"
                    plan_ref['find_cc'] = True
                    #Analizo si el plan es agrupado
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_con_cc'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                    indicator_id)
                        self.find_and_load_plan_yearly_indicator_and_analytic_account(budget_plan_child,
                                                                                       indicator_id,
                                                                                       analytic_account_id,
                                                                                       plan_ref,
                                                                                       True)
                    else:
                        plan_ref['plan_indicator_con_cc'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                    indicator_id)
                else:
                    if plan_ref['parent_type'] != 'cc':
                        plan_ref['parent_type'] = 'sin_cc'
                    if budget_plan_child.bunched:
                        #Si es agrupado analizo sus hijos
                        plan_ref['plan_indicator_sin_cc'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                    indicator_id)
                        self.find_and_load_plan_yearly_indicator_and_analytic_account(budget_plan_child,
                                                                                       indicator_id,
                                                                                       analytic_account_id,
                                                                                       plan_ref,
                                                                                       True)
                    else:
                        plan_ref['plan_indicator_sin_cc'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                    indicator_id)
        if plan_ref['parent_type'] == 'cc' :
            #Si el plan padre es general se favorece a su hijo en su totalidad
            if plan_ref['plan_indicator_con_cc'] >= plan_ref['plan_indicator_cc_sub_level']:
                if plan_ref['plan_indicator_sin_cc_sub_level'] == 0 and \
                   plan_ref['plan_indicator_cc_otro_sub_level'] == 0:
                    plan = plan_ref['plan_indicator_con_cc']
                else:
                    plan = plan_ref['plan_indicator_cc_sub_level']
            else:
                plan =  plan_ref['plan_indicator_con_cc']
        else:
            #El padre no es cc
            if plan_ref['find_cc']:
                plan_restante = plan_ref['plan_indicator_sin_cc'] - (plan_ref['plan_indicator_sin_cc_sub_level'] + plan_ref['plan_indicator_cc_otro_sub_level']) 
                if plan_restante >= plan_ref['plan_indicator_con_cc']:
                    plan =  plan_ref['plan_indicator_con_cc']
                else:
                    plan =  plan_restante
            else: #No encontro el plan para ese centro de costo
                plan =  plan_ref['plan_indicator_sin_cc'] - plan_ref['plan_indicator_cc_otro_sub_level']
        return plan


    def find_and_load_plan_monthly_indicator_and_analytic_account(self,
                                                                  budget_plan,
                                                                  indicator_id,
                                                                  analytic_account_id,
                                                                  this_month,
                                                                  plan_ref,
                                                                  level_dos):
        #Selecciono los hijo de ese plan porque ya comprobe que tiene hijos
        budget_plan_child_ids = budget_plan.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Analizo si ya encontro el indicador con la cuenta analitica y no lo 
                #ha encontrado
                if budget_plan_child.analytic_account_id.id == analytic_account_id \
                   and not plan_ref['find_cc']:
                    plan_ref['find_cc'] = True
                    #Busco su presupuesto
                    plan_ref['plan_indicator_con_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                      indicator_id,
                                                                                                      this_month)
                else:
                    if not budget_plan_child.analytic_account_id and level_dos:
                        plan_ref['plan_indicator_sin_cc_sub_level'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                                    indicator_id,
                                                                                                                    this_month)
                    else:
                        if budget_plan_child.analytic_account_id.id != analytic_account_id and level_dos:
                            plan_ref['plan_indicator_cc_otro_sub_level'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                                    indicator_id,
                                                                                                                    this_month)
                        else:
                            if budget_plan_child.analytic_account_id.id == analytic_account_id and level_dos:
                                plan_ref['plan_indicator_cc_sub_level'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                                        indicator_id,
                                                                                                                        this_month)
                        
                #Si no lo ha encontrado y tiene planes hijos lo busco en sus hijos
                if not plan_ref['find_cc'] and budget_plan_child.bunched:
                    self.find_and_load_plan_monthly_indicator_and_analytic_account(budget_plan_child,
                                                                                   indicator_id,
                                                                                   analytic_account_id,
                                                                                   this_month, 
                                                                                   plan_ref,
                                                                                   False)


    def find_and_load_plan_yearly_indicator_and_analytic_account(self,
                                                                 budget_plan,
                                                                 indicator_id,
                                                                 analytic_account_id,
                                                                 plan_ref,
                                                                 level_dos):
        #Selecciono los hijo de ese plan porque ya comprobe que tiene hijos
        budget_plan_child_ids = budget_plan.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Analizo si ya encontro el indicador con la cuenta analitica y no lo 
                #ha encontrado
                if budget_plan_child.analytic_account_id.id == analytic_account_id \
                   and not plan_ref['find_cc']:
                    plan_ref['find_cc'] = True
                    #Busco su presupuesto
                    plan_ref['plan_indicator_con_cc'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                indicator_id)
                else:
                    if not budget_plan_child.analytic_account_id and level_dos:
                        plan_ref['plan_indicator_sin_cc_sub_level'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                              indicator_id)
                    else:
                        if budget_plan_child.analytic_account_id.id != analytic_account_id and level_dos:
                            plan_ref['plan_indicator_cc_otro_sub_level'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                                   indicator_id)
                        else:
                            if budget_plan_child.analytic_account_id.id == analytic_account_id and level_dos:
                                plan_ref['plan_indicator_cc_sub_level'] += self.get_budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                                        indicator_id)
                        
                #Si no lo ha encontrado y tiene planes hijos lo busco en sus hijos
                if not plan_ref['find_cc'] and budget_plan_child.bunched:
                    self.find_and_load_plan_yearly_indicator_and_analytic_account(budget_plan_child,
                                                                                  indicator_id,
                                                                                  analytic_account_id,
                                                                                  plan_ref,
                                                                                  False)


    def find_and_load_plan_monthly_indicator(self, budget_plan,
                                             indicator_id,
                                             this_month,
                                             plan_ref,
                                             level_dos,
                                             partent_id_cc):
        #Selecciono los hijo de ese plan porque ya comprobe que tiene hijos
        budget_plan_child_ids = budget_plan.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Analizo si ya encontro el indicador con la cuenta analitica y no lo 
                #ha encontrado
                if not budget_plan_child.analytic_account_id and \
                   not plan_ref['find_sin_cc']:
                    plan_ref['find_sin_cc'] = True
                    #Busco su presupuesto
                    plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                      indicator_id,
                                                                                                      this_month)
                else:
                    if budget_plan_child.analytic_account_id and level_dos and \
                       budget_plan_child.analytic_account_id.id != partent_id_cc:
                        plan_ref['plan_indicator_cc_sub_level'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                                    indicator_id,
                                                                                                                    this_month)
                    else:
                        if not budget_plan_child.analytic_account_id and level_dos:
                                plan_ref['plan_indicator_sin_cc_sub_level'] += self.budged_planning_for_indicator_and_month(budget_plan_child.plan_indicator_ids,
                                                                                                                            indicator_id,
                                                                                                                            this_month)
                        
                #Si no lo ha encontrado y tiene planes hijos lo busco en sus hijos
                if not plan_ref['find_sin_cc'] and budget_plan_child.bunched:
                    self.find_and_load_plan_monthly_indicator(budget_plan_child,
                                                              indicator_id,
                                                              this_month, 
                                                              plan_ref,
                                                              False,
                                                              partent_id_cc)


    def find_and_load_plan_yearly_indicator(self, budget_plan,
                                             indicator_id,
                                             plan_ref,
                                             level_dos,
                                             partent_id_cc):
        #Selecciono los hijo de ese plan porque ya comprobe que tiene hijos
        budget_plan_child_ids = budget_plan.child_ids
        for budget_plan_child in budget_plan_child_ids:
            #Analizo si el plan contiene al indicador
            if self.conteins_indicator(budget_plan_child, indicator_id):
                #Analizo si ya encontro el indicador con la cuenta analitica y no lo 
                #ha encontrado
                if not budget_plan_child.analytic_account_id and \
                   not plan_ref['find_sin_cc']:
                    plan_ref['find_sin_cc'] = True
                    #Busco su presupuesto
                    plan_ref['plan_indicator_sin_cc'] += self.budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                            indicator_id)
                else:
                    if budget_plan_child.analytic_account_id and level_dos and \
                       budget_plan_child.analytic_account_id.id != partent_id_cc:
                        plan_ref['plan_indicator_cc_sub_level'] += self.budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                      indicator_id)
                    else:
                        if not budget_plan_child.analytic_account_id and level_dos:
                                plan_ref['plan_indicator_sin_cc_sub_level'] += self.budged_planning_for_indicator(budget_plan_child.plan_indicator_ids,
                                                                                                                  indicator_id)
                        
                #Si no lo ha encontrado y tiene planes hijos lo busco en sus hijos
                if not plan_ref['find_sin_cc'] and budget_plan_child.bunched:
                    self.find_and_load_plan_yearly_indicator(budget_plan_child,
                                                              indicator_id,
                                                              plan_ref,
                                                              False,
                                                              partent_id_cc)


    def budged_planning_for_indicator_and_month (self, budget_plan_indicator_list, 
                                                indicador_id,
                                                month):
        """
        Method that he looks for the plan in the list of the Butget 
        Plan Indicartor of type Mensual once the indicator was  
        given and the month
        """
        plan = 0.0
        for iterable in budget_plan_indicator_list:
            if iterable.indicator_id.id == indicador_id:
                if month == 1:
                    plan = plan + iterable.january
                elif month == 2:
                    plan = plan + iterable.february
                elif month == 3:
                    plan = plan + iterable.march
                elif month == 4:
                    plan = plan + iterable.april
                elif month == 5:
                    plan = plan + iterable.may
                elif month == 6:
                    plan = plan + iterable.june
                elif month == 7:
                    plan = plan + iterable.july
                elif month == 8:
                    plan = plan + iterable.august
                elif month == 9:
                    plan = plan + iterable.september
                elif month == 10:
                    plan = plan + iterable.october
                elif month == 11:
                    plan = plan + iterable.november
                elif month == 12:
                    plan = plan + iterable.december
         
        return plan


    def get_budged_planning_for_indicator (self, budget_plan_indicator_list, 
                                                     indicador_id):
        """
        Method that he looks for in the list of the Butget Plan 
        Indicartor of annual rate once the indicator was  given 
        the plans
        """
        plan = 0.0
        for iterable in budget_plan_indicator_list:
            if iterable.indicator_id.id == indicador_id:
                plan = plan + iterable.total_annual
        
        return plan


    def conteins_indicator(self, budget_plan_child, indicator_id):
        """
        Method to examine if the plan contains the indicator
        """
        for plan_indicator in budget_plan_child.plan_indicator_ids:
            if plan_indicator.indicator_id.id == indicator_id:
                return True
        
        return False


    def search_budget_plan_approved_ids (self, cr, year, indicador_id):
        """
        Method that he looks for all them, go from the budget plans
        of the year specified, that he be the status: Approved, 
        the level, be : Budget Plan and that they have the specified indicator
        """
        cr.execute("SELECT bp.id \
                    FROM  df_budget_plan as bp\
                    INNER JOIN df_budget_plan_indicator as bpi  ON (bp.id = bpi.plan_id) \
                    WHERE (bp.year = %s) AND \
                          (bp.state = 'approved') AND \
                          (bp.level = 'general_budget_plan') AND \
                          (bpi.indicator_id = %s)", (year, indicador_id))
         
        tupla = cr.fetchone()
        if type(tupla) is not NoneType:
            return tupla[0] or 0 
        else:
            return 0


    def get_sum_debit_account_periodo_analytic_indicator (self, cr,
                                                          periodo_id, 
                                                          analytic_account_id,
                                                          indicator_id):
        """
        Method than search all the debits of the lines of movement in 
        the specified period that he have the indicator and the analytical 
        selected account
        """
        cr.execute('SELECT (sum(debit)) as tot_debit \
                        FROM account_move_line  as l \
                        WHERE l.period_id = %s and \
                        l.analytic_account_id = %s and \
                        l.indicator_id = %s', (periodo_id,
                                               analytic_account_id,
                                               indicator_id))
        return cr.fetchone()[0] or 0.0


    def get_sum_credit_account_periodo_analytic_indicator (self, cr,
                                                           periodo_id,
                                                           analytic_account_id,
                                                           indicator_id):
        """
        Method than search all the credit of the lines of movement in 
        the specified period that he have the indicator and the analytical 
        selected account
        """
        cr.execute('SELECT (sum(credit)) as tot_debit \
                        FROM account_move_line  as l \
                        WHERE l.period_id = %s and \
                        l.analytic_account_id = %s and \
                        l.indicator_id = %s', (periodo_id,
                                               analytic_account_id,
                                               indicator_id))
         
        return cr.fetchone()[0] or 0.0


    def get_sum_debit_account_periodo_indicador (self, cr,
                                                 periodo_id, indicador_id):
        """
        Method than search all the debits of the lines of movement in 
        the specified period that he have the indicator 
        selected
        """
        cr.execute('SELECT (sum(debit)) as tot_debit \
                        FROM account_move_line  as l \
                        WHERE l.period_id = %s and \
                        l.indicator_id = %s', (periodo_id, indicador_id))
        return cr.fetchone()[0] or 0.0

    def get_sum_credit_account_periodo_indicador (self, cr,
                                                 periodo_id, indicador_id):
        """
        Method than search all the credit of the lines of movement in 
        the specified period that he have the indicator 
        selected
        """
        cr.execute('SELECT (sum(credit)) as tot_debit \
                        FROM account_move_line  as l \
                        WHERE l.period_id = %s and \
                        l.indicator_id = %s', (periodo_id, indicador_id))
        
        return cr.fetchone()[0] or 0.0


    _constraints = [
         (_check_analitic_indicator_accounting_or_indicador_accounting,
          _("The account move line the journal selected: the field "
           "Indicator is required. \n "
            "Please check it before approve!"),
          ['indicator_id']),]
    
df_account_move_line_accounting_bg()
