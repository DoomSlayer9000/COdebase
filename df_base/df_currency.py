# -*- coding: UTF-8 -*-
from osv import osv


class res_currency(osv.osv):
    _name = "res.currency"
    _inherit = "res.currency"

    def _init_config(self, cr, uid, *args):
        context = {}
        all_currencies = self.search(cr, uid, [], context)
        vals = {
            'active': False
        }
        self.write(cr, uid, all_currencies, vals)

res_currency()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
