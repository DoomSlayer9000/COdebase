{
    'name' : 'Business Intelligence Commons',
    'version': '0.1',
    'author': 'Desoft Cuba.',
    'category': 'Business Intelligence',
    "website": "http://www.notdefined.com",
    "depends" : ["df_bi"],
    "description": """ ERP enterprise solutions application on Cuba perspective """,
    "init_xml" :  [],
    "update_xml" : [],
    "demo_xml" : [],    
    "active": False,
    "installable": True,
    'images': ['static/src/img/*.*'], 
                
    'js': ['static/lib/ccc/Base.js',
           'static/lib/ccc/jquery.tooltip.js',
           'static/lib/ccc/protovis-d3.3.js',
           'static/lib/ccc/protovis-msie.js',
           'static/lib/ccc/tipsy.js',
           'static/lib/ccc/pvc-d1.0.js',
           'static/lib/ccc/pvcDocUtils.js',
           'static/lib/jqplot/jquery.jqplot.js',
           'static/lib/jqplot/jqplot.barRenderer.js',
           'static/lib/jqplot/jqplot.categoryAxisRenderer.js',
           'static/lib/jqplot/jqplot.canvasAxisTickRenderer.js',
           'static/lib/jqplot/jqplot.canvasTextRenderer.js',
           'static/lib/jqplot/jqplot.canvasAxisLabelRenderer.js',
           #cycle
           'static/lib/cycle/jquery.cycle.lite.js',
           #datatable libraries
           
           'static/lib/datatable/jquery.dataTables.js',
           'static/lib/datatable/FixedColumns.js',
           'static/lib/datatable/dataTables.scroller.js',
           'static/src/js/df_bi_commons.js'],    
           
    'css': ['static/src/css/*.css',
            'static/src/css/datatables/*.css'
            ],
    'qweb' : ['static/src/xml/*.xml'],
    'icon':'/df_bi/static/src/img/icon.png'
    
}
