'''
Created on Mar 27, 2013

@author: adre
'''

from osv import osv, fields
from tools.translate import _
import time

class df_internal_control_subprocess_eval_graph_bar(osv.osv_memory):
    
    _name = 'df.internal.control.process.graph.bar'
    _description = 'Internal Control Wizard Graph Bar'
    
    _columns = {
        'company_id':
            fields.many2one('res.company', 'Company', required=True),
        'state':
            fields.selection([('process', 'Process'),
                              ('subprocess', 'Subprocess'),
                              ('unit', 'Organizational Unit')], 'Organizational Unit', 
                             required=True, store=False),
    }
    
    def deleting_records_uid(self, cr, uid, obj_graph_str=None):
        obj_graph = self.pool.get(obj_graph_str)
        ids = obj_graph.search(cr, uid, [('create_uid', '=', uid)])
        obj_graph.unlink(cr, uid, ids)
    
    def execute(self, cr, uid, ids, context=None):
        
        if not context:
            context = {}
        
        item = self.browse(cr, uid, ids[0])
        
        res = {
            'name': _('Bar Graph'),
            'view_type': 'form',
            'view_mode': 'tree,graph',
            'res_model': None,
            'view_id': False,
            'type': 'ir.actions.act_window',
            'context': context,  
        }
        
        values_organizational_unit = {
            'evaluation_plan_id':None,
            'organizational_unit_id':None,            
            'type_evaluation_id':None,
            'date':time.strftime('%Y-%m-%d'),  
            'type_evaluation_scale':0,          
        }
        
        values_process = {
            'process_id':None,
            'type_evaluation_id':None,
            'date':time.strftime('%Y-%m-%d'),  
            'type_evaluation_scale':0,          
        }
        
        values_subprocess = {
            'evaluation_plan_id':None,
            'subprocess_id':None,            
            'type_evaluation_id':None,
            'date':time.strftime('%Y-%m-%d'),  
            'type_evaluation_scale':0,          
        }
        
        map_init = {}
        map_end = {}
        
        date = time.strftime('1000-1-1')
        eval_obj = None
        
        organizational_unit_ids = self.pool.get('df.internal.control.organizational.unit').search(cr, uid, 
                                [('company_id.id', '=', item.company_id.id)])
        
        list_unit_subprocess = []
        for org_unit_obj in self.pool.get('df.internal.control.organizational.unit').browse(cr, uid, organizational_unit_ids):
            unit_subprocess_list = org_unit_obj.unit_subprocess_responsible_ids
            if len(unit_subprocess_list):
                for unit_subprocess_item in unit_subprocess_list:
                    list_unit_subprocess.append(unit_subprocess_item.id)
                    
        subprocess_ids = self.pool.get('df.internal.control.subprocess').\
                            search(cr, uid, 
                                   [('unit_subprocess_responsible_ids', 'in', 
                                     list_unit_subprocess)])
                            
        eval_subprocess_ids = self.pool.get('df.internal.control.evaluation.subprocess').\
                            search(cr, uid, [('subprocess_id', 'in', subprocess_ids)])
                  
        if item.state == 'process':
            average = 0
            
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.graph.bar.evaluation.process')
           
            obj_type_evaluation = self.pool.get('df.internal.control.typeevaluation')
            
            process_ids = self.pool.get('df.internal.control.process').\
                  search(cr, uid, [('subprocess_ids', 'in', subprocess_ids)])
            
            #llenar map_init
            
            for eval_subprocess_id in self.pool.get('df.internal.control.evaluation.subprocess').browse(cr, uid, eval_subprocess_ids):
                for id_pro in process_ids:
                    if id_pro == eval_subprocess_id.subprocess_id.process_id.id:
                        map_init.setdefault(eval_subprocess_id.subprocess_id.process_id, []).append((eval_subprocess_id.evaluation_plan_id, eval_subprocess_id))
                        break

            #buscar mayor
            
            lista = []
            
            for it in map_init:
                if len(map_init[it]) > 1:
                    for idx in map_init[it]:
                        if date <= idx[0].date_evaluation: 
                            date = idx[0].date_evaluation
                            eval_obj = idx[1]
                            if len(lista) == 0:
                                lista.append((idx[0], eval_obj))
                            else:
                                if lista[0][0].date_evaluation == idx[0].date_evaluation:
                                    lista.append((idx[0], eval_obj))
                                else:
                                    lista = [(idx[0], eval_obj)]
                    map_init[it] = lista
            
            for it in map_init:
                map_init[it] = [map_init[it],average]
                if len(map_init[it][0]) > 1:
                    sum_value = 0
                    for idx in map_init[it][0]:
                        sum_value = sum_value + idx[1].type_evaluation.scale
                    average = sum_value / len(map_init[it][0])
                else:
                    obj = map_init[it][0]
                    average = obj[0][1].type_evaluation.scale
                map_init[it][1] = average
                average = 0
                
            for it in map_init:
                values_process['process_id'] = it.id
                obj_subp_end = map_init[it][0][0]
                values_process['date'] = obj_subp_end[0].date_evaluation
                values_process['type_evaluation_scale'] = map_init[it][1]
                
                if values_process['type_evaluation_scale'] == 2:
                    obj_type_evaluation_id = obj_type_evaluation.search(cr, uid,
                                [('index', '=', 4)])
                    values_process['type_evaluation_id'] = obj_type_evaluation_id[0]
                elif values_process['type_evaluation_scale'] == 3:
                    obj_type_evaluation_id = obj_type_evaluation.search(cr, uid,
                                [('index', '=', 3)])
                    values_process['type_evaluation_id'] = obj_type_evaluation_id[0]
                elif values_process['type_evaluation_scale'] == 4:
                    obj_type_evaluation_id = obj_type_evaluation.search(cr, uid,
                                [('index', '=', 2)])
                    values_process['type_evaluation_id'] = obj_type_evaluation_id[0]
                elif values_process['type_evaluation_scale'] == 5:
                    obj_type_evaluation_id = obj_type_evaluation.search(cr, uid,
                                [('index', '=', 1)])
                    values_process['type_evaluation_id'] = obj_type_evaluation_id[0]
                self.pool.get('df.internal.control.graph.bar.evaluation.process').create(cr, uid, values_process)
            
            res['name'] = _('Recent Assessments By Process') 
            res['res_model'] = 'df.internal.control.graph.bar.evaluation.process'
            
            
                  
        elif item.state == 'subprocess':
            self.deleting_records_uid(cr, uid, 
                        'df.internal.control.graph.bar.evaluation.subprocess')

            #llenar map_init
            for eval_subprocess_id in self.pool.get('df.internal.control.evaluation.subprocess').browse(cr, uid, eval_subprocess_ids):
                map_init.setdefault(eval_subprocess_id.subprocess_id, []).append((eval_subprocess_id.evaluation_plan_id, eval_subprocess_id))
            
            #buscar mayor
            for it in map_init:
                if len(map_init[it]) > 1:
                    for idx in map_init[it]:
                        if date < idx[0].date_evaluation: 
                            date = idx[0].date_evaluation
                            eval_obj = idx[1]
                    map_init[it] = [(idx[0], eval_obj)]
                                
            for id_map_init in map_init:
                eval_plan_obj_temp = map_init[id_map_init][0][0]
                eval_subprocess_obj_temp = map_init[id_map_init][0][1]
                values_subprocess['subprocess_id'] = id_map_init.id
                values_subprocess['type_evaluation_id'] = eval_subprocess_obj_temp.type_evaluation.id
                values_subprocess['type_evaluation_scale'] = eval_subprocess_obj_temp.type_evaluation.scale
                values_subprocess['evaluation_plan_id'] = eval_plan_obj_temp.id
                values_subprocess['date'] = eval_plan_obj_temp.date_evaluation
                values_subprocess['evaluation_subprocess_id'] = eval_subprocess_obj_temp.id
                self.pool.get('df.internal.control.graph.bar.evaluation.subprocess').create(cr, uid, values_subprocess)
            
            res['name'] = _('Recent Assessments By Subprocess') 
            res['res_model'] = 'df.internal.control.graph.bar.evaluation.subprocess'
            
        else:
            self.deleting_records_uid(cr, uid, 
                            'df.internal.control.graph.bar.evaluation.organizational.unit')
            
            eval_plan_ids = self.pool.get('df.internal.control.evaluation.plan').\
                                    search(cr, uid, [])
            obj_eval_plan = self.pool.get('df.internal.control.evaluation.plan')
            
            #llenar map_init
            for eval_plan_id in obj_eval_plan.browse(cr, uid, eval_plan_ids):
                map_init.setdefault(eval_plan_id.organizational_unit_id, []).append(eval_plan_id)
                    
            #ordenar los planes por fecha
            
            for it in map_init:
                if len(map_init[it]) > 1:
                    for idx in map_init[it]:
                        if date < idx.date_evaluation: 
                            date = idx.date_evaluation
                            eval_obj = [idx]
                    map_init[it] = eval_obj
    
            # llenar mapa final
            for idx in map_init:
                obj_eva = map_init[idx]
                if item.company_id.id == obj_eva[0].organizational_unit_id.company_id.id:
                    map_end.setdefault(obj_eva[0].organizational_unit_id, []).append(map_init[idx][0])
            
            for idx_end in map_end:
                values_organizational_unit['organizational_unit_id'] = map_end[idx_end][0].organizational_unit_id.id
                values_organizational_unit['date'] = map_end[idx_end][0].date_evaluation
                values_organizational_unit['type_evaluation_id'] = map_end[idx_end][0].type_evaluation_id.id
                values_organizational_unit['type_evaluation_scale'] = map_end[idx_end][0].type_evaluation_id.scale
                values_organizational_unit['evaluation_plan_id'] = map_end[idx_end][0].id
                self.pool.get('df.internal.control.graph.bar.evaluation.organizational.unit').create(cr, uid, values_organizational_unit)
            
            res['name'] = _('Recent Assessments By Organizational Unit') 
            res['res_model'] = 'df.internal.control.graph.bar.evaluation.organizational.unit'

        return res

df_internal_control_subprocess_eval_graph_bar()

        
