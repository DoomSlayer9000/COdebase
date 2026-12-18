# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw

def is_inserted(id, collection):
    """ Returns the position in which ``id`` is inserted in ``collection``
    :param id: identification
    :type id: int
    :param collection: list of dictionaries
    :type collection: list
    :return: Position of ``id`` in ``collection``, -1 otherwise
    """
    for i in range(0,len(collection)):
        if collection[i].get('id', False)==id:
            return i
    return -1

class df_hr_p2(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(df_hr_p2, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_data': self.get_data
        })
        self.logo = False
        self.data = []

    def get_data(self):
        job_obj = self.pool.get('hr.job')
        pos_ids = self.pool.get('df.hr.position').search(self.cr, self.uid, [('is_training','=',False)])
        job_ids = job_obj.search(self.cr, self.uid, [('position_id','in',pos_ids)])
        result = []

        for job in job_obj.browse(self.cr, self.uid, job_ids):
            pos_dpto = is_inserted(job.department_id.id, result)
            if pos_dpto == -1: # no esta insertado
                result.append({ 'id': job.department_id.id,
                                'name': job.department_id.name,
                                'total_cubierta': job.no_occupied_job,
                                'total_propuesta': job.no_approved_job,
                                'total_aprobada': job.no_approved_job,
                                'plantillas': [{'id': job.type_workforce.id or 0,
                                                'name': job.type_workforce.name or '',
                                                'plazas': [{'cargo': job.position_id.name, 'grupo_escala': job.salarial_group_id.name, 'categ_ocup': job.occupational_cat_id.code, 'nivel_prep': job.scholarly_level_id.name, 'cubierta': job.no_occupied_job, 'propuesta': job.no_approved_job, 'aprobada': job.no_approved_job}]
                                                }]
                                })
            else:
                result[pos_dpto]['total_cubierta'] += job.no_occupied_job
                result[pos_dpto]['total_propuesta'] += job.no_approved_job
                result[pos_dpto]['total_aprobada'] += job.no_approved_job
                pos_plant = is_inserted(job.type_workforce.id, result[pos_dpto].get('plantillas',[]))
                if pos_plant == -1:
                    result[pos_dpto]['plantillas'].append({ 'id': job.type_workforce.id,
                                                            'name': job.type_workforce.name,
                                                            'plazas': [{'cargo': job.position_id.name, 'grupo_escala': job.salarial_group_id.name, 'categ_ocup': job.occupational_cat_id.code, 'nivel_prep': job.scholarly_level_id.name, 'cubierta': job.no_occupied_job, 'propuesta': job.no_approved_job, 'aprobada': job.no_approved_job}]
                                                            })
                else:
                    result[pos_dpto]['plantillas'][pos_plant]['plazas'].append({'cargo': job.position_id.name, 'grupo_escala': job.salarial_group_id.name, 'categ_ocup': job.occupational_cat_id.code, 'nivel_prep': job.scholarly_level_id.name, 'cubierta': job.no_occupied_job, 'propuesta': job.no_approved_job, 'aprobada': job.no_approved_job })

        return result


report_sxw.report_sxw('report.df_hr.p2', 'hr.job', 'addons/df_hr/report/df_hr_p2.rml', parser=df_hr_p2, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
