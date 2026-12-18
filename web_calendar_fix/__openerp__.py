{
    "name": "web calendar correction",
    "version": "1.0",
    "author" : "DesoftOpenERP SA",
    "category": "Hidden",
    "description": """
OpenERP Web Calendar Scheduler translation load correction
==========================================================

This module treated to load the available Web Calendar scheduler translation
according to an available user session with localization information
    """,
    "depends": ['web', 'web_calendar'],
    "js": [
        # for the moment a fake js for web module consideration
        #'static/src/js/web_calendar_fixer.js'
        ],
#    "css": [
#        'static/lib/dhtmlxScheduler/codebase/ext/dhtmlxscheduler_ext.css',
#        'static/src/css/web_calendar.css'
#        ],
#    'qweb' : [
#        "static/src/xml/*.xml",
#        ],
    'active': True,
#    'auto_install': True,
#    'installable': False,
}
