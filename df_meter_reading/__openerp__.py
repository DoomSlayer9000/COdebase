{
     'name'        : 'Meter Readings',
     'version'     : '1.0.0',
     "category"    : 'Tools',
     'description' : '    Module to manage meter readings of equipment. You can manage:    * Meter Readings    ',
     'author'      : 'OpenERP SA',
     'maintainer'  : '',
     'website'     : 'http://www.openerp.com',
     'license'     : '',
     'installable' : True,
     'active'      : False,
     'depends': ['df_base', 'product'
     ],
     'init_xml': [
     ],
     'update_xml': [
        'wizard/view/df_meter_reading_history_view.xml',
        'wizard/view/df_meter_reading_add_view.xml',
        'wizard/view/df_meter_reading_usage_view.xml',
        'view/df_meter_readings_view.xml'
     ],
     'demo_xml': [
     ],
     'test': [
     ]
}
