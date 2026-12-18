# -*- coding: utf-8 -*-
{
    'name': "Employee's Contracts",
    'version': '1.0',
    'author': 'Desoft Hlg',
    'category': 'Human Resources',
    'complexity': "easy",
    "website": "http://www.desoft.cu",
    'images': ['images/desoft.png', 'images/desoft-hover.png'],
    'depends': ['df_hr_base', 'hr_contract', 'resource', 'df_report_base'],
    'description': """
Employee's Contracts covers:
============================
    * Contracts
    * Payroll Movements
    * And contract's attachments

Related to the employee's info adds:
====================================
    * Relatives
    * Political Affiliations
    * Awards
    * Trips to other countries
    * Scholarity Level
    * Languages
    * Driving License,etc...

For the correct use of this module you have to define in the
following order these concepts:
    * Jobs
    * Working Schedules
    * Employees

This module adds to the general dashboard of Human Resource  a list of employees who have
their medical exam overpassed.

This module allows you to manage the contracts establish between
employees and the company.
          """ ,
    "init_xml": [
                   'data/df_hr_data.xml',
                   'data/df_hr_contract_data.xml',
                   'data/df_hr_job_schedule_data.xml',
                   'data/df_hr_classifier_data.xml', ],
    "update_xml": [
                   'security/df_hr_security.xml',
                   'security/ir.model.access.csv',
                   'security/ir_rule.xml',
                   'workflow/df_hr_contract_workflow.xml',
                   'wizard/df_hr_init_config.xml',
                   'wizard/df_hr_employee_new_wzd_view.xml',
                   'wizard/df_hr_payroll_movement_wzd_view.xml',
                   'wizard/df_hr_employee_code_wzd_view.xml',
                   'view/df_hr_job_view.xml',
                   'view/df_hr_contract_view.xml',
                   'view/df_hr_employee_view.xml',
                   'view/df_hr_company_view.xml',
                   'view/df_hr_employee_info_view.xml',
                   'view/df_hr_payroll_movement_view.xml',
                   'view/df_hr_workstation_view.xml',
                   'view/df_hr_driving_license_view.xml',
                   'view/df_hr_classifier_view.xml',
                   'view/df_hr_job_schedule_view.xml',
                   'view/df_hr_menu.xml',
                   'view/df_hr_classifier_menu.xml',
                   'view/df_hr_contract_menu.xml',
                   'view/df_hr_payroll_movement_menu.xml',
                   'report/df_hr_report_view.xml',
                   'view/df_hr_board.xml',
                   'view/df_hr_job_schedule_menu.xml',
                   'report/df_hr_employee_historial_view.xml',
                   'report/df_hr_tree_report_view.xml',
                   'report/df_hr_tree_report_menu.xml',
                   'report/df_hr_payroll_move.xml',
                   'report/df_hr_aeel.xml',
                   'report/df_hr_exp_baja.xml',
                   'report/df_hr_guia_doc_exp.xml',
                   'report/df_hr_exp_bajas_rct.xml',
                   'report/df_hr_exp_bajas_1.xml',
                   'report/df_hr_anexo_1.xml',
                   'report/df_hr_anexo_2.xml',
                   'report/df_hr_snc125.xml',
                   'report/df_hr_ep_1.xml',
                   'report/df_hr_ep_2.xml',
                   'report/df_hr_el.xml',
                   'report/df_hr_p2.xml',
                   'report/df_hr_p2_wzd_view.xml',
                   'report/df_hr_approved_jobs.xml',
                   'report/df_hr_approved_jobs_wzd_view.xml',
                   'report/df_hr_jobs_by_category.xml',
                   'report/df_hr_jobs_by_category_wzd_view.xml',
                   'report/df_hr_approved_occupied_jobs.xml',
                   'report/df_hr_approved_occupied_jobs_wzd_view.xml',
                   'report/df_hr_vacancy_jobs_by_dp.xml',
                   'report/df_hr_vacancy_jobs_by_dp_wzd_view.xml',
                   'report/df_hr_total_vacancy_jobs.xml',
                   'report/df_hr_total_vacancy_jobs_wzd_view.xml',
                   'report/df_hr_actual_situation_jobs.xml',
                   'report/df_hr_actual_situation_jobs_wzd_view.xml',
                   'report/df_hr_p4.xml',
                   'report/df_hr_p4_wzd_view.xml',
                   'report/df_hr_p4_total.xml',
                   'report/df_hr_p4_total_wzd_view.xml',
                   'report/df_hr_p1.xml',
                   'report/df_hr_p1_wzd_view.xml',
                   'report/df_hr_occupational_cat.xml',
                   'report/df_hr_occupational_cat_wzd_view.xml',
                   'report/df_hr_fluctuation.xml',
                   'report/df_hr_fluctuation_wzd_view.xml'
                   ],
    'demo_xml': ['demo/df_hr_demo.xml'],
    'test':[],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': False,
    'css': [ 'static/src/css/hr.css' ],
}

