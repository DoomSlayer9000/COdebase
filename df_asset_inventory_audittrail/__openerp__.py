{
     'name'        : 'Audit Trail - Asset Inventory',
     'version'     : '1.0.0',
     'category'    : 'Audit Trail',
     'description' : '',
     'author'      : 'Desoft',
     'maintainer'  : 'Desoft',
     'website'     : 'www.desoft.cu',
     'license'     : '',     
     'depends': [
        'df_audittrail', 'df_asset_inventory'
     ],
     'init_xml': [
        'data/df_asset_inventory_audittrail_data.xml',
     ],
     'update_xml': [
     ],
     'demo_xml': [
     ],
     'test': [
     ],
     'auto_install': True,
     'installable' : True,
}