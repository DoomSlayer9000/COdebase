{
     'name': 'Maintenance Plan',
     'version': '1.0',
     "category"    : 'Maintenance',
     'description': """Module to manage maintenance plan. \n
     You can manage: \n
           * Maintenance Plan \n
           * Schedule of maintenance plan \n
           * Need for material resources \n
           * Need for human resources  """,
     'author': 'Desoft',
     'maintainer': 'Desoft',
     'website': 'http://www.desoft.cu',
     'license': '',
     'installable': True,
     'active': False,
     'depends': ['df_maintenance_preventive'],
     'init_xml': [
     ],
     'update_xml': [
                    'security/ir.model.access.csv',
                    'workflow/df_maintenance_plan_workflow.xml',
                    'report/view/df_maintenance_plan_report.xml', 
                    'wizard/view/df_maintenance_plan_object_view.xml', 
                    'view/df_maintenance_plan_view.xml',                                      
                    'view/df_maintenance_plan_main_menu.xml'
     ],
     'demo_xml': [
                  'demo/df_maintenance_plan_demo.xml',
     ],
     'test': [
     ]
}
