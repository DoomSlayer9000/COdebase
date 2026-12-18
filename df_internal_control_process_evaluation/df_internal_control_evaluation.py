#!/usr/bin/env python 
# -*- coding: utf-8 -*-
'''
Created on July 10, 2012

@author: soporte
'''

from lxml import etree

from osv import osv, fields
from tools.translate import _


class df_internal_control_evaluation(osv.osv):
    """Evaluation"""
    _name = 'df.internal.control.evaluation'
    _description = 'Evaluation'
    _columns = {
        'evaluation_subprocess_id':
            fields.many2one('df.internal.control.evaluation.subprocess',
                            'Subprocess Evaluation',
                            domain="[('evaluation_plan_id', '=', evaluation_plan_id),('invalidated_id', '=', False)]",
                            ondelete='cascade'),
        'variable_evaluation_id':
            fields.many2one('df.internal.control.variable.evaluation',
                            'Variable Evaluation', required=True,
                            domain="[('subprocess_id', '=', False)]",
                            ondelete='cascade'),
        'option_evaluation_id':
            fields.many2one('df.internal.control.option.evaluation',
                            'Option of Evaluation',
                            domain="[('variable_evaluation_id', '=', variable_evaluation_id)]"),
        'evaluation_result':
            fields.float('Evaluation Result', False, readonly=True),
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan',
                           'Evaluation Plan'),
    }

    _defaults = {
         'evaluation_plan_id' : 
            lambda self, cr, uid, context : 
                context['evaluation_plan_id'] 
                    if context and 'evaluation_plan_id' in context else None,
    }
    
    def fields_view_get(self, cr, uid, view_id=None, view_type='tree',
                            context=None, toolbar=False, submenu=False):
        res = super(df_internal_control_evaluation, self).fields_view_get(cr, uid,
        view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        if view_type == 'tree':
            doc = etree.XML(res['arch'])
            for node in doc.xpath("//field[@name='variable_evaluation_id']"):
                node.set('domain', "[('subprocess_id', '=', evaluation_subprocess_id)]")
            res['arch'] = etree.tostring(doc)
        return res

    def create(self, cr, uid, vals, context=None):
        res_id = super(df_internal_control_evaluation, self).create(cr, uid,
                                                        vals, context=context)
        # Updating result of Evaluation Subprocess
        eval_subprocess_id = self.pool.\
                            get('df.internal.control.evaluation.subprocess').\
                                browse(cr, uid, vals['evaluation_subprocess_id'])
        result = eval_subprocess_id._function_result()[0][1]
        self.pool.get('df.internal.control.evaluation.subprocess').write(cr, uid,
                        [vals['evaluation_subprocess_id']], {
                                                           'result': result
                                                           }, context=context)
        # Updating type_evaluation of Evaluation Plan
        eval_plan_id = self.pool.get('df.internal.control.evaluation.plan').\
                                browse(cr, uid, vals['evaluation_plan_id'])
        type_evaluation = eval_plan_id.\
                    _function_get_type_evaluation()[vals['evaluation_plan_id']]
        self.pool.get('df.internal.control.evaluation.plan').write(cr, uid,
                        [vals['evaluation_plan_id']], {
                                    'type_evaluation_id':type_evaluation
                                    }, context=context)
        return res_id

    def write(self, cr, uid, ids, vals, context=None):
        res = super(df_internal_control_evaluation, self).write(cr, uid, ids,
                                                        vals, context=context)
        if vals.get('option_evaluation_id', False):
            # Updating result of Evaluation Subprocess
            eval_subprocess_id = self.browse(cr, uid, ids[0]).evaluation_subprocess_id
            result = eval_subprocess_id._function_result()[0][1]
            self.pool.get('df.internal.control.evaluation.subprocess').write(cr,
                        uid, [eval_subprocess_id.id], {
                                                     'result': result
                                                     }, context=context)
            # Updating type_evaluation of Evaluation Plan  
            eval_plan_id = self.browse(cr, uid, ids[0]).evaluation_plan_id
            type_evaluation = eval_plan_id._function_get_type_evaluation()[eval_plan_id.id]
            self.pool.get('df.internal.control.evaluation.plan').write(cr, uid,
                        [eval_plan_id.id], {
                                    'type_evaluation_id':type_evaluation
                                    }, context=context)
        return res

    def unlink(self, cr, uid, ids, context=None):
        if not len(ids):
            return False

        res_id = True
        for evaluation_id in self.browse(cr, uid, ids):
            eval_subprocess_id = evaluation_id.evaluation_subprocess_id
            eval_plan_id = evaluation_id.evaluation_plan_id
            res_id = super(df_internal_control_evaluation, self).\
                        unlink(cr, uid, evaluation_id.id, context=context)

            # Updating result of Evaluation Subprocess
            result = eval_subprocess_id._function_result()[0][1]
            self.pool.get('df.internal.control.evaluation.subprocess').write(cr,
                        uid, [eval_subprocess_id.id], {
                                                     'result': result
                                                     }, context=context)
            # Updating type_evaluation of Evaluation Plan
            type_evaluation = eval_plan_id._function_get_type_evaluation()[eval_plan_id.id]
            self.pool.get('df.internal.control.evaluation.plan').write(cr, uid,
                        [eval_plan_id.id], {
                                    'type_evaluation_id': type_evaluation
                                    }, context=context)

        return res_id

    def onchange_variable_count(self, cr, uid, ids, context=None):
        values = {}
        subprocess_obj = self.pool.get('df.internal.control.subprocess').\
                                browse(cr, uid, context.get('subprocess_id'))
        if len(subprocess_obj.variable_evaluation_ids) < 10:
            values = {
              'warning': {
                  'title': _('Attention'),
                  'message': _('You cannot create the evaluation, you should define 10 variable associate to the subprocess (%s)') % (subprocess_obj.name)
              },
              'value': {
                'variable_evaluation_id': None
              }
            }

        return values

    def onchange_variable_evaluation_domain(self, cr, uid, ids,
                                        evaluation_subprocess_id, context=None):
        values = {}

        eval_item = self.pool.get('df.internal.control.evaluation.subprocess').\
                            browse(cr, uid, evaluation_subprocess_id)

        values['value'] = {
            'option_evaluation_id': None
        }

        if len(eval_item.subprocess_id.variable_evaluation_ids) < 10:
            values['warning'] = {
                'title': _('Attention'),
                'message': _('No puede crear la evaluación, debe definir 10 variables asociada al subproceso (%s)') % (eval_item.subprocess_id.name)
            }
            values['value'] = {
                'evaluation_subprocess_id': None,
                'evaluation_plan_id': None
            } 
            values['domain'] = {
                'variable_evaluation_id': 
                    [('subprocess_id', '=', False)]
            }
        return values
    
    def onchange_evaluation_result(self, cr, uid, ids, option_evaluation_id, variable_evaluation_id,
                                   context=None):
        if not option_evaluation_id:
            return {
                'value':{
                    'evaluation_result': 0.0
                }
            }
            
        option_value = self.pool.get('df.internal.control.option.evaluation').\
                            browse(cr, uid, option_evaluation_id).value * self.pool.get('df.internal.control.variable.evaluation').browse(cr, uid, variable_evaluation_id).weighting
        return {
            'value':{
                'evaluation_result': option_value
            }
        }
    
    def onchange_plan_evaluation(self, cr, uid, ids, variable_evaluation_id,
                                   context=None):
        
        subprocess_id = self.pool.\
                            get('df.internal.control.variable.evaluation').\
                                browse(cr, uid, variable_evaluation_id).\
                                    subprocess_id
        
        plan_evaluation_id = self.pool.\
                                get('df.internal.control.evaluation.plan').\
                                    search(cr, uid,
                                       [('subprocess_ids',
                                         'in', subprocess_id.id)])
        
        if not len(plan_evaluation_id):
            plan_evaluation_id = None
        
        return {
            'value':{
                'evaluation_plan_id': plan_evaluation_id[0]
            }
        }
    
    def _check_plan_subprocess_variable_concurrency(self, cr, uid, ids):
        plan_obj = self.browse(cr, uid, ids[0]).evaluation_plan_id
        subprocess_obj = self.browse(cr, uid, ids[0]).evaluation_subprocess_id
        variable_obj = self.browse(cr, uid, ids[0]).variable_evaluation_id

        eval_obj = self.pool.get('df.internal.control.evaluation')
        eval_ids = eval_obj.search(cr, uid,
                         [('evaluation_plan_id', '=', plan_obj.id),
                         ('evaluation_subprocess_id', '=', subprocess_obj.id),
                         ('variable_evaluation_id', '=', variable_obj.id)])
        if len(eval_ids) > 1:
            return False
        return True    

    def _check_object_belongs(self, cr, uid, ids):
        plan_obj = self.browse(cr, uid, ids[0]).evaluation_plan_id
        subprocess_obj = self.browse(cr, uid, ids[0]).evaluation_subprocess_id
        variable_obj = self.browse(cr, uid, ids[0]).variable_evaluation_id
        option_obj = self.browse(cr, uid, ids[0]).option_evaluation_id
        
        plan_search_ids = self.pool.get('df.internal.control.evaluation.plan').\
                                search(cr, uid,
                                       [('id', '=', plan_obj.id),
                                            ('evaluation_subprocess_ids', 'in',
                                                 subprocess_obj.id)])
        if not len(plan_search_ids):
            raise osv.except_osv(_('Error'),
                                 _('La evaluación de subproceso (%s) no pertence al plan de evaluación (%s)' 
                                   % (subprocess_obj.name, plan_obj.name)))
            
        subprocess_search_ids = self.pool.\
                            get('df.internal.control.evaluation.subprocess').\
                                search(cr, uid,
                                       [('id', '=', subprocess_obj.id),
                                            ('subprocess_id', '=',
                                                variable_obj.subprocess_id.id)])
        if not len(subprocess_search_ids):
            raise osv.except_osv(_('Error'),
                                 _('La variable de evaluación  (%s) no pertenece a la evaluación de subproceso (%s)'
                                   % (variable_obj.name, subprocess_obj.name))) 
        
        variable_search_ids = self.pool.\
                            get('df.internal.control.variable.evaluation').\
                                search(cr, uid,
                                       [('id', '=', variable_obj.id),
                                            ('option_evaluation_ids', 'in',
                                                option_obj.id)])
        if not len(variable_search_ids):
            raise osv.except_osv(_('Error'),
                                 _('La opción de evaluación (%s) no pertenece a la variable de evaluación (%s)'
                                   % (option_obj.name, variable_obj.name)))    
        return True

    _constraints = [(_check_plan_subprocess_variable_concurrency,
                     'Evaluation already exists', ['evaluation_plan_id',
                                                'evaluation_subprocess_id',
                                                'variable_evaluation_id']),
                    (_check_object_belongs,
                     'Not Belong', ['evaluation_plan_id', 'evaluation_subprocess_id',
                          'variable_evaluation_id', 'option_evaluation_id'])
                    ]
    
df_internal_control_evaluation()
