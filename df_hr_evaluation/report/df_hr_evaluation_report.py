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

import tools
from osv import fields,osv

class hr_evaluation_report(osv.osv):
    _inherit = 'hr.evaluation.report' 
    #Do not touch _name it must be same as _inherit
    #_name = 'hr.evaluation.report' 
   
    _description = "Evaluations Statistics"
    _auto = False
    _rec_name = 'date'
    _columns = {
          'nbr':fields.integer('Qty of evaluations', readonly=True),
          'period_id':fields.many2one('hr_evaluation.plan.phase', 'Phase', required=False), 
          'rating_id': fields.many2one('df.hr.evaluation.model.rating', 'Job Performance', required=False),
          'state': fields.selection([('draft', 'New'),
                                       ('progress', 'Evaluator opinion'),
                                       ('done', 'Done'),
                                       ('cancel', 'Cancelled'),
                                       ], 'State', required=True, readonly=True),
        'evaluator_id':fields.many2one('hr.employee', 'Evaluator', required=False),
        'employee_department_id':fields.many2one('hr.department', 'Department', required=False),
        'employee_position_id':fields.many2one('df.hr.position', 'Position', required=False),
        # char para que al agrupar no sume
        'total_evaluation': fields.float('Total', digits=(2, 2)), 
        #'total_evaluation':fields.char('Total evaluation', size=64, required=False, readonly=False), 
        
          }
    _order = 'create_date desc'
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'hr_evaluation_report')
        cr.execute("""
        create or replace view hr_evaluation_report as (
        select
            min(s.id) as id,
            date_trunc('day',s.create_date) as create_date,
            to_char(s.create_date, 'YYYY-MM-DD') as day,
            s.employee_id,                     
            s.plan_id,
            s.date as deadline,
            s.date_close as closed,
            to_char(s.create_date, 'YYYY') as year,
            to_char(s.create_date, 'MM') as month,                  
            s.state,count(s.*) as nbr,
            s.progress as progress_bar,
            /**/
            s.period_id,
            s.rating_id,
            s.evaluator_id,
            s.total_evaluation,
            e.department_id as employee_department_id,
            e.position_id as employee_position_id
                     
    
        from   
            hr_evaluation_evaluation s 
        LEFT JOIN
            hr_employee e on (s.employee_id=e.id)
            
        GROUP BY
            s.create_date,
            date_trunc('day',s.create_date),
            to_char(s.create_date, 'YYYY-MM-DD'),
            to_char(s.create_date, 'YYYY'),
            to_char(s.create_date, 'MM'),
            s.state,
            s.employee_id,
            s.date,
            s.date_close,
            s.progress,
            s.plan_id,                    
            s.rating_id,
            /**/
            s.period_id,
            s.evaluator_id,
            total_evaluation,
            employee_department_id,
            employee_position_id
            
            );
        """)
#=======================================================================
# ALTER Table hr_evaluation_report
#    OWNER TO openerpuser;
#=======================================================================

hr_evaluation_report()

class df_hr_evaluations_report(osv.osv):
    _name = "df.hr.evaluations.report"
    _description = "Nominatives Evaluations"    
    _auto = False
    
    _columns = {
        'name': fields.char('Name',size = 30, readonly=True),        
        'emp_name': fields.char('Employee Name', size = 30,readonly=True),
        'department_id': fields.many2one('hr.department','Department',readonly=True),
        'code': fields.char('Employee Code', size = 30,readonly=True),        
        'evaluation':fields.char('Evaluations', size=128, readonly=True),
        'total_evaluation': fields.integer('Total evaluation'),    
        'start_date': fields.date('Start date'), 
        'end_date': fields.date('End date'),
    }
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_evaluations_report')
        cr.execute("""create or replace view df_hr_evaluations_report as (
           SELECT              
              resource_resource.code AS code, 
              hr_employee.full_name AS emp_name,
              hr_employee.department_id AS department_id,
              hr_evaluation_evaluation.total_evaluation AS total_evaluation, 
              df_hr_evaluation_model_evaluation.description AS evaluation, 
              hr_evaluation_plan_phase.start_date AS start_date, 
              hr_evaluation_plan_phase.end_date AS end_date,
              coalesce(hr_evaluation_evaluation.id,hr_employee.id+1) AS id,              
              'evaluations'::varchar(30) as name
            FROM hr_employee
               inner join resource_resource on (hr_employee.resource_id = resource_resource.id)  
               left outer join hr_evaluation_evaluation on (hr_employee.id = hr_evaluation_evaluation.employee_id) AND hr_evaluation_evaluation.state = 'done'                
               left outer join hr_evaluation_plan on (hr_evaluation_evaluation.plan_id = hr_evaluation_plan.id)
               left outer join df_hr_evaluation_model_evaluation on (hr_evaluation_plan.model_evaluation_id = df_hr_evaluation_model_evaluation.id)
               left outer join hr_evaluation_plan_phase on (hr_evaluation_evaluation.period_id = hr_evaluation_plan_phase.id)
            WHERE
               resource_resource.active = TRUE
        )""")
df_hr_evaluations_report()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

