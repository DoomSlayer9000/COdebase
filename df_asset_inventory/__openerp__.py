{
    'name' : 'Desoft Asset Inventory',
    'version' : '1.0',
    'author' : 'Desoft',
    'website' : 'wwww.desoft.cu',
    'category' : 'Accounting & Finance',
    'depends' : [
        'df_asset','base'
    ],
    'update_xml': [
        'security/df_asset_inventory_security.xml',
        'security/ir.model.access.csv',
        'view/df_asset_inventory_view.xml',
        'view/df_asset_planning_view.xml',
        'data/df_asset_inventory_sequence.xml',
        'report/df_asset_inventory_reports.xml'

    ],
    'demo_xml' : [
    ],
    'test' : [
    ],
    'installable'        : 'True',
    'active'        : 'False',
    'auto_install'        : 'True',
}
