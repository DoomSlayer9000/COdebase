{
    "name" : "Desoft Asset Magnament",
    "version" : "1.0",
    "author" : "Desoft",
    "website" : "wwww.desoft.cu",
    "category" : "Accounting & Finance",
    'depends': ['df_work_order','df_stock_asset','df_procurement'],
    'init_xml': ['data/df_asset_location_data.xml',
                 'data/df_asset_stock_sequence.xml'],
    'update_xml': [
                   'security/ir.model.access.csv',
                   'view/df_asset_stock_picking_view.xml',
                   'view/df_asset_move_view.xml',
    ],
    'demo_xml': [],
    'test': [],
    "active": False,
    "installable": True
}
