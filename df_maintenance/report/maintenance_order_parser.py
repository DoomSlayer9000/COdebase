import time
from tools.translate import _
from df_maintenance import df_maintenance_utils
from report import report_sxw

class maintenance_order_parser(report_sxw.rml_parse):
    
   def __init__(self, cr, uid, name, context=None):
        super(maintenance_order_parser, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'get_selection_desc': df_maintenance_utils.get_selection_desc
        })

report_sxw.report_sxw('report.Maintenance_Work_Order', 'df.maintenance.work.order', 'df_maintenance/report/maintenance_order.rml', parser=maintenance_order_parser, header="False")

