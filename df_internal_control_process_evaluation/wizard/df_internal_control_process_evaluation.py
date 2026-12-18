'''
Created on Oct 2, 2012

@author: antonio.david
'''

from osv import osv, fields
from tools.translate import _
import time

class df_internal_control_subprocess_eval_evaluation(osv.osv_memory):
    _name = 'df.internal.control.process.evaluation'
    _description = 'Internal Control Wizard Evaluation'
    
    _columns = {
        'state':
            fields.selection([('subprocess_evaluation', 'Subprocess evaluation'),
                              ('process_evaluation', 'Process evaluation'),
                              ('organizational_unit_evaluation', 'Organizational unit evaluation'),
                              ('company_evaluation', 'Company evaluation')], 'State', 
                             required=True, store=False),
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
            'responsible_id': None,        
            'type_evaluation_id': None,
            'date': time.strftime('%Y-%m-%d'),
        }
        
        values_company = {
            'evaluation_plan_id': None,
            'company_id': None,    
            'responsible_id': None,        
            'type_evaluation_id': None,
            'date': time.strftime('%Y-%m-%d'),
        }
        
        values_subprocess = {
            'evaluation_plan_id': None,
            'subprocess_id': None,
            'responsible_id': None,
            'type_evaluation_id': None,
            'result': None,
            'date': time.strftime('%Y-%m-%d'),
        }
        
        values_process = {
            'evaluation_plan_id': None,
            'process_id': None,            
            'responsible_id': None,
            'type_evaluation_id': None,
            'result': None,
            'date': time.strftime('%Y-%m-%d'),
        }
        
        res = {
            'name': _('Trend Graph'),
            'view_type': 'form',
            'view_mode': 'tree',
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
                
        if item.state == 'subprocess_evaluation':
            
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.wizard.subprocess.evaluation')
                       
            obj_eva_sub_ids = obj_eval_subp_plan.search(cr, uid,
                                [('evaluation_plan_id.type_evaluation_period_id.id', '=', item.periodicity.id), 
                                 ('evaluation_plan_id.date_evaluation', '>=', item.start_date),
                                 ('evaluation_plan_id.date_evaluation', '<=', item.end_date)])
            
            for id_obj_eva in obj_eva_sub_ids:                    
                values_subprocess['date'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).evaluation_plan_id.date_evaluation
                values_subprocess['type_evaluation_id'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).type_evaluation.id                
                values_subprocess['evaluation_plan_id'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).evaluation_plan_id.id
                values_subprocess['responsible_id'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).evaluation_plan_id.responsible_id.id
                values_subprocess['subprocess_id'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).subprocess_id.id
                values_subprocess['result'] = obj_eval_subp_plan.browse(cr, uid, id_obj_eva).result
                self.pool.get('df.internal.control.wizard.subprocess.evaluation').create(cr, uid, values_subprocess)
            
            res['name'] = _('Evaluations By Subprocess') 
            res['res_model'] = 'df.internal.control.wizard.subprocess.evaluation'
            
        elif item.state == 'process_evaluation':
            
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.wizard.process.evaluation')
                        
            obj_eva_sub_ids = obj_eval_subp_plan.search(cr, uid,
                                [('evaluation_plan_id.type_evaluation_period_id.id', '=', item.periodicity.id), 
                                 ('evaluation_plan_id.date_evaluation', '>=', item.start_date),
                                 ('evaluation_plan_id.date_evaluation', '<=', item.end_date)])
            
            for eval_sub_plan_id in obj_eval_subp_plan.browse(cr, uid, obj_eva_sub_ids):
                map_init.setdefault((eval_sub_plan_id.evaluation_plan_id, eval_sub_plan_id.subprocess_id.process_id), []).append(eval_sub_plan_id)
            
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
                values_process['responsible_id'] = map_init[it][0][0].evaluation_plan_id.responsible_id.id
                values_process['process_id'] = map_init[it][0][0].subprocess_id.process_id.id
                values_process['result'] = map_init[it][1]
                
                type_eval_id = self.pool.get('df.internal.control.typeevaluation').\
                         search(cr, uid, [
                               ('low_rank', '<=', values_process['result']),
                               ('high_rank', '>=', values_process['result'])])
                
                values_process['type_evaluation_id'] = type_eval_id[0]
                    
                self.pool.get('df.internal.control.wizard.process.evaluation').create(cr, uid, values_process)
                
            res['name'] = _('Evaluations By Process') 
            res['res_model'] = 'df.internal.control.wizard.process.evaluation'
            
        elif item.state == 'organizational_unit_evaluation':        
            
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.wizard.organizationalunit.evaluation')
                                       
            obj_ids = obj_eval_plan.search(cr, uid,
                                [('type_evaluation_period_id.id', '=', item.periodicity.id), 
                                 ('date_evaluation', '>=', item.start_date),
                                 ('date_evaluation', '<=', item.end_date)])
            
            for id_obj in obj_ids:                    
                values_organizational_unit['date'] = obj_eval_plan.browse(cr, uid, id_obj).date_evaluation
                values_organizational_unit['type_evaluation_id'] = obj_eval_plan.browse(cr, uid, id_obj).type_evaluation_id.id                
                values_organizational_unit['evaluation_plan_id'] = obj_eval_plan.browse(cr, uid, id_obj).id
                values_organizational_unit['responsible_id'] = obj_eval_plan.browse(cr, uid, id_obj).responsible_id.id
                values_organizational_unit['organizationalunit_id'] = obj_eval_plan.browse(cr, uid, id_obj).organizational_unit_id.id
                values_organizational_unit['result'] = obj_eval_plan.browse(cr, uid, id_obj).result
                
                self.pool.get('df.internal.control.wizard.organizationalunit.evaluation').create(cr, uid, values_organizational_unit)
                        
            res['name'] = _('Evaluations By Organizational Unit') 
            res['res_model'] = 'df.internal.control.wizard.organizationalunit.evaluation'
            
        else:
            
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.wizard.company.evaluation')
                        
            obj_ids = obj_eval_plan.search(cr, uid,
                                [('type_evaluation_period_id.id', '=', item.periodicity.id), 
                                 ('date_evaluation', '>=', item.start_date),
                                 ('date_evaluation', '<=', item.end_date)])
            
            for eval_plan_id in obj_eval_plan.browse(cr, uid, obj_ids):
                map_init.setdefault(eval_plan_id.organizational_unit_id.company_id, []).append(eval_plan_id)
                        
            for it in map_init:
                map_init[it] = [map_init[it],average]                
                if len(map_init[it][0]) >= 1:
                    sum_value = 0
                    for idx in map_init[it][0]:                        
                        sum_value = sum_value + idx.result                        
                    average = sum_value / len(map_init[it][0])                
                map_init[it][1] = average                
                average = 0

            for it in map_init:
                values_company['date'] = map_init[it][0][0].date_evaluation
                values_company['evaluation_plan_id'] = map_init[it][0][0].id
                values_company['responsible_id'] = map_init[it][0][0].responsible_id.id
                values_company['company_id'] = map_init[it][0][0].organizational_unit_id.company_id.id
                values_company['result'] = map_init[it][1]
                
                type_eval_id = self.pool.get('df.internal.control.typeevaluation').\
                         search(cr, uid, [
                               ('low_rank', '<=', values_company['result']),
                               ('high_rank', '>=', values_company['result'])])
                         
                values_company['type_evaluation_id'] = type_eval_id[0]                
                    
                self.pool.get('df.internal.control.wizard.company.evaluation').create(cr, uid, values_company)
            
            res['name'] = _('Evaluations By Company') 
            res['res_model'] = 'df.internal.control.wizard.company.evaluation'
            
        return res

df_internal_control_subprocess_eval_evaluation()
