
from osv import fields, osv


class res_partner(osv.osv):

    _inherit = 'res.partner'

    _columns = {
        'sales_ids': fields.one2many('sale.order', 'partner_id', 'Sale Orders that refers a Partner.', domain=['|',('state','=','draft'),('state','=','manual')], readonly=True),
        'invoice_ids': fields.one2many('account.invoice', 'partner_id', 'Invoices that refers a Partner.', domain=[('state','=','open'), ('type','=','out_invoice')], readonly=True),
    }

res_partner()
