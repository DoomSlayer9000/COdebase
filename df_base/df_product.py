# -*- coding: utf-8 -*-

import re
from tools.translate import _
from osv import osv, fields
from datetime import datetime
from lxml import etree

class product_product(osv.osv):
    _name = "product.product"
#    _description = "Product inheritance"
    _inherit = "product.product"

    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        reads = self.read(cr, uid, ids, ['name', 'categ_id'], context=context)
        res = []
        for record in reads:
            name = record['name']
            if record['categ_id']:
                categ = self.pool.get('product.category').browse(cr, uid, record['categ_id'][0], context=context)
                name = ((name + ' / ') or ' ') +  categ.name_get()[0][1]
            res.append((record['id'], name))
        return res

    _columns = {
        'ean13': fields.char('EAN13', size=13, help="Is a 13 digit (12 data and 1 check) barcoding standard."
                                                    " That is divided in four parts, from left to right: ""\n"
                                                    "- Country code: Based on the enterprise location. It uses 3 digits" "\n"
                                                    "- Enterprise code: Uses 4 or 5 digits to identifies the brand owner" "\n"
                                                    "- Product code: Complete the 12 digits." "\n"
                                                    "- Check code: For better understand of how to form this digit, visit:" "\n"
                                                    "http://en.wikipedia.org/wiki/International_Article_Number_%28EAN%29 "),

        'parent_id': fields.many2one('product.product','Parent'),

    }
product_product()

class product_pricelist_version(osv.osv):
    _inherit = "product.pricelist.version"
    _description = "Pricelist Version"

    def _validation_date(self, cr, uid, ids, context=None):
        actual = self.read(cr, uid, ids[0], ['date_start', 'date_end'])
        if actual['date_end'] < actual['date_start']:
            return False
        return True

    _constraints = [
        (_validation_date, 'The ending date of the version rate must be greater than the start date!',
            ['date_start', 'date_end'])
    ]

product_pricelist_version()

