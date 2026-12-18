# -*- coding: UTF-8 -*-
from osv import osv


class product_pricelist(osv.osv):
    _inherit = "product.pricelist"

    def _init_config(self, cr, uid, *args):
        context = {}
        
        product_price_type_oc_model = self.pool.get("product.price.type")
        product_price_list_oc_model = self.pool.get("product.pricelist")
        
        company_id = self.pool.get('res.company')._company_default_get(cr, uid, 'product.template', None)
        company = self.pool.get('res.company').browse(cr, uid, company_id, None)
        
        currency_id = company.currency_id.id
        
        pricelist_ids = self.search(cr, uid, [], context)
        pricelist_objs = self.browse(cr, uid, pricelist_ids, None)
        for obj in pricelist_objs:
            version_objs = obj.version_id
            for version in version_objs:
                items_id = version.items_id
                for item in items_id:
                    price_type = product_price_type_oc_model.browse(cr, uid, item.base, context)
                    if price_type.currency_id.id != currency_id:
                        product_price_type_oc_model.write(cr, uid, [item.base], {'currency_id': currency_id})
            if obj.currency_id.id != currency_id:
                product_price_list_oc_model.write(cr, uid, [obj.id], {'currency_id': currency_id})
            
product_pricelist()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
