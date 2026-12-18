from openerp.osv import fields, osv, orm


class res_company(osv.osv):
    _name = "res.company"
    _inherit = "res.company"
    _description = "Desoft company structure representations"
   
   
    _columns = {
        'code_versat': fields.char('Code Versat', size=50),
    }
    
res_company()