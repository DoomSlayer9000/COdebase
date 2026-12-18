'''
Created on Oct 2, 2012

@author: antonio.david
'''

from osv import osv, fields
from tools.translate import _
import time

class df_internal_control_subprocess_eval_graph_trend(osv.osv_memory):
    _name = 'df.internal.control.process.graph.trend'
    _description = 'Internal Control Wizard Graph Trend'
    
    _columns = {
        'state':
            fields.selection([('process', 'Process'),
                              ('subprocess', 'Subprocess'),
                              ('unit', 'Organizational unit')], 'State', 
                             required=True, store=False),
        'organizational_unit_id':
            fields.many2one('df.internal.control.organizational.unit', 
                            'Organizational unit', readonly=True,
                            states={'unit':[('required',True), 
                                            ('readonly',False)]}),
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess', 
                            readonly=True,
                            states={'subprocess':[('required',True),
                                                  ('readonly',False)]}), 
        'process_id':
            fields.many2one('df.internal.control.process', 'Process', 
                            readonly=True,
                            states={'process':[('required',True), 
                                               ('readonly',False)]}),
        'periodicity': 
            fields.many2one('df.internal.control.typeevaluationperiod', 
                            'Type evaluation period', required=True),
        'start_date':
            fields.date('Start Date', required=True),    
        'end_date':
            fields.date('End Date', required=True),  
    }
    
    _defaults = {  
        'start_date': lambda *a: time.strftime('%Y-%m-%d'),
        'end_date': lambda *a: time.strftime('%Y-%m-%d'),
    }
    
    
    def deleting_records_uid(self, cr, uid, obj_graph_str=None):
        obj_graph = self.pool.get(obj_graph_str)
        ids = obj_graph.search(cr, uid, [('create_uid', '=', uid)])
        obj_graph.unlink(cr, uid, ids)
        
    def execute(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        
        item = self.browse(cr, uid, ids[0])
        
        values_organizational_unit = {
            'evaluation_plan_id': None,
            'organizational_unit_id': None,            
            'type_evaluation_id': None,
            'date': time.strftime('%Y-%m-%d'),  
            'type_evaluation_scale': 0,          
        }
        
        values_process = {
            'evaluation_plan_id': None,
            'process_id': None,
            'type_evaluation_id': None,
            'date': time.strftime('%Y-%m-%d'),  
            'result': 0,          
        }
        
        values_subprocess = {
            'evaluation_plan_id': None,
            'subprocess_id': None,            
            'type_evaluation_id': None,
            'date': time.strftime('%Y-%m-%d'),  
            'type_evaluation_scale': 0,
            'evaluation_subprocess_id': None,     
        }
        
        
        res = {
            'name': _('Trend Graph'),
            'view_type': 'form',
            'view_mode': 'tree,graph',
            'res_model': None,
            'view_id': False,
            'type': 'ir.actions.act_window',
            'context': context,  
        }
        
        map_init = {}
        average = 0
        
        obj_eval_plan = self.pool.get('df.internal.control.evaluation.plan')
        obj_eval_subp_plan = self.pool.get('df.internal.control.evaluation.subprocess')
        obj_type_evaluation = self.pool.get('df.internal.control.typeevaluation')
        
        
        if item.state == 'process':
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.graph.evaluation.process')
            values_process['process_id'] = item.process_id.id
            
            obj_eva_sub_ids = obj_eval_subp_plan.search(cr, uid,
                                [('subprocess_id.process_id.id', '=', item.process_id.id),
                                 ('evaluation_plan_id.type_evaluation_period_id.id', '=', item.periodicity.id), 
                                 ('evaluation_plan_id.date_evaluation', '>=', item.start_date),
                                 ('evaluation_plan_id.date_evaluation', '<=', item.end_date)])
            
            #llenar map_init
            for eval_sub_plan_id in obj_eval_subp_plan.browse(cr, uid, obj_eva_sub_ids):
                map_init.setdefault(eval_sub_plan_id.evaluation_plan_id, []).append(eval_sub_plan_id)
            
            for it in map_init:
                map_init[it] = [map_init[it],average]
                if len(map_init[it][0]) >= 1:
                    sum_value = 0
                    for idx in map_init[it][0]:
                        sum_value = sum_value + idx.result_total
                    average = sum_value / 100                
                map_init[it][1] = average
                average = 0
                
            for it in map_init:
                values_process['date'] = map_init[it][0][0].evaluation_plan_id.date_evaluation
                values_process['evaluation_plan_id'] = map_init[it][0][0].evaluation_plan_id.id
                values_process['result'] = map_init[it][1]
                
                type_eval_id = self.pool.get('df.internal.control.typeevaluation').\
                         search(cr, uid, [
                               ('low_rank', '<=', values_process['result']),
                               ('high_rank', '>=', values_process['result'])])
                
                values_process['type_evaluation_id'] = type_eval_id[0]
                
                self.pool.get('df.internal.control.graph.evaluation.process').create(cr, uid, values_process)
                
            res['name'] = _('Trend Assessments By Process') 
            res['res_model'] = 'df.internal.control.graph.evaluation.process'
            
        elif item.state == 'subprocess':
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.graph.evaluation.subprocess')
            values_subprocess['subprocess_id'] = item.subprocess_id.id
            
            obj_eva_sub_ids = obj_eval_subp_plan.search(cr, uid,
                                [('subprocess_id', '=', item.subprocess_id.id),
                                 ('evaluation_plan_id.type_evaluation_period_id.id', '=', item.periodicity.id), 
                                 ('evaluation_plan_id.date_evaluation', '>=', item.start_date),
                                 ('evaluation_plan_id.date_evaluation', '<=', item.end_date)])
            
            for id_obj_eva in obj_eva_sub_ids:                    
                values_subprocess['date'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).evaluation_plan_id.date_evaluation
                values_subprocess['type_evaluation_id'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).type_evaluation.id
                values_subprocess['type_evaluation_scale'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).type_evaluation.scale
                values_subprocess['evaluation_plan_id'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).evaluation_plan_id.id
                values_subprocess['evaluation_subprocess_id'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).id
                self.pool.get('df.internal.control.graph.evaluation.subprocess').create(cr, uid, values_subprocess)
                    
            res['name'] = _('Trend Assessments By Subprocess') 
            res['res_model'] = 'df.internal.control.graph.evaluation.subprocess'
            
        else:
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.graph.evaluation.organizational.unit')
            values_organizational_unit['organizational_unit_id'] = item.organizational_unit_id.id
                            
            obj_ids = obj_eval_plan.search(cr, uid,
                                [('organizational_unit_id', '=', item.organizational_unit_id.id),
                                 ('type_evaluation_period_id.id', '=', item.periodicity.id), 
                                 ('date_evaluation', '>=', item.start_date),
                                 ('date_evaluation', '<=', item.end_date)])
            for id_obj in obj_ids:                    
                values_organizational_unit['date'] = obj_eval_plan.browse(cr, uid, id_obj).date_evaluation
                values_organizational_unit['type_evaluation_id'] = obj_eval_plan.browse(cr, uid, id_obj).type_evaluation_id.id
                values_organizational_unit['type_evaluation_scale'] = obj_eval_plan.browse(cr, uid, id_obj).type_evaluation_id.scale
                values_organizational_unit['evaluation_plan_id'] = obj_eval_plan.browse(cr, uid, id_obj).id
                self.pool.get('df.internal.control.graph.evaluation.organizational.unit').create(cr, uid, values_organizational_unit)
                    
            res['name'] = _('Trend Assessments By Organizational Unit') 
            res['res_model'] = 'df.internal.control.graph.evaluation.organizational.unit'
             
        return res

df_internal_control_subprocess_eval_graph_trend()
