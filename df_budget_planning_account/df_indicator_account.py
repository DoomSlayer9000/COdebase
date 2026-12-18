# -*- coding: utf-8 -*-

from osv import fields, osv
from pkg_resources import require

class df_indicator_account(osv.osv):
    
    _name = "df.indicator"
    _inherit = 'df.indicator'
    
    _columns = {
        'require_budget_planning_indicator':fields.boolean('Budget Plans Control', require=False,
                                                           help="Select this option if he wishes to analyze the total balance correlated "
                                                           "to the indicator and/or in the event that the analytical account be selected, "
                                                           "from the Budget Plan."),
    }

    _defaults = {
                 'require_budget_planning_indicator': False
     }
df_indicator_account ()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
