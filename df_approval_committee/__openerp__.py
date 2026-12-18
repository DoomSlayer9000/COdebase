{
    "name" : "CRM EPE",
    "version": "0.1",
    "author" : "OpenErp - Desoft S.A",
    "website" : "",
    "category" : "CRM - Approve Committee",
    "depends" : ["df_hr_base"],
    "description": """ Approve Committee functionality """,
    "init_xml" : [
        'security/df_approval_committee_security.xml',                
        'security/ir.model.access.csv', 
#        'security/ir.rule.csv',
    ],
    "update_xml": [
        'view/df_approval_committee_view.xml',
        'view/main_menu.xml',
        'view/df_approval_committee_approve_view.xml',
        'wizard/df_approval_committe_doc_wzd.xml',
        'wizard/df_approval_committee_act_approve_view.xml',
        'wizard/df_approval_committee_agreement_approve_view.xml'
    ],
    'demo_xml': [],
    "installable": True,
    "active": False
}
