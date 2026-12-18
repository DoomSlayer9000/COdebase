
from osv import fields, osv
import decimal_precision as dp 
import netsvc




class res_partner(osv.osv):

    _inherit = 'res.partner'

    _columns = {            
        'purchase_ids': fields.one2many('purchase.order', 'partner_id', 'Partner that refers to partner',  domain=[ '|', ('state','=','draft'), ('state','=','approved') ]),
        'invoice_purchases_ids': fields.one2many('account.invoice', 'partner_id', 'Partner that refers to partner', domain=[('state','=','open'), ('type','=','in_invoice')], ),
    }

res_partner()

