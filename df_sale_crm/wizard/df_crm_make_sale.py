# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from datetime import datetime,date,timedelta

class df_crm_make_sale(osv.osv_memory):
    """ Make sale  order for crm """
    
    _inherit = 'crm.make.sale'
    
    def get_ofert_lines(self,cr,uid,ids,lead,make,partner,partner_addr,pricelist,fpos,lines_to_create,context):
        date_today = fields.date.context_today(self,cr,uid,context=context)
        due_date = (date.today()+timedelta(1)).strftime('%Y-%m-%d')
        
        vals = {
                   'origin': _('Opportunity: %s') % str(lead.name),
                   'section_id': lead.section_id and lead.section_id.id or False,
                   'categ_id': lead.categ_id and lead.categ_id.id or False,
                   'shop_id': make.shop_id.id,
                   'partner_id': partner.id,
                   'pricelist_id': pricelist,
                   'partner_invoice_id': partner_addr['invoice'],
                   'partner_order_id': partner_addr['contact'],
                   'partner_shipping_id': partner_addr['delivery'],
                   'date_order': date_today,
                   'due_date': due_date,
                   'fiscal_position': fpos,
                   'order_line': lines_to_create,
                   'note': "\n".join([lead.name, lead.description if lead.description else "",]),
               }
        
        return vals;
        
    def makeOrder(self, cr, uid, ids, context=None):
       
       if context is None:
           context = {}

       case_obj = self.pool.get('crm.lead')
       sale_obj = self.pool.get('sale.order')
       partner_obj = self.pool.get('res.partner')
       data = context and context.get('active_ids', []) or []
       product_id = self.pool.get('product.product')
        
       for make in self.browse(cr, uid, ids, context=context):
           make.close = 1
           products_ids = product_id.search(cr, uid, [('categ_id','=',make.product_category.id)])
           lines_to_create = []
           
           if context.get('ref'):
               ref = context.get('ref')
               if "product.product" in ref:
                   products_ids.append(int(ref.split(",")[1]))
           if context.get('ref2'):
               ref2 = context.get('ref2')
               if "product.product" in ref2:
                   products_ids.append(int(ref2.split(",")[1]))
                   
           for product in product_id.browse(cr, uid, products_ids, context):
               line = {
                       'name': product.name,
                       'product_id': product.id,
                       'price_unit': product.list_price,
                       'product_uom_qty': 1.0,
                       'product_uom': product.uom_id.id,
                       'product_packaging': product.packaging,
                       'line_partner_id': make.partner_id.id,
                   }
               lines_to_create.append((0, 0, line))
               
           partner = make.partner_id
           partner_addr = partner_obj.address_get(cr, uid, [partner.id],
                   ['default', 'invoice', 'delivery', 'contact'])
           pricelist = partner.property_product_pricelist.id
           fpos = partner.property_account_position and partner.property_account_position.id or False
           new_ids = []
           for case in case_obj.browse(cr, uid, data, context=context):
               if not partner and case.partner_id:
                   partner = case.partner_id
                   fpos = partner.property_account_position and partner.property_account_position.id or False
                   partner_addr = partner_obj.address_get(cr, uid, [partner.id],
                           ['default', 'invoice', 'delivery', 'contact'])
                   pricelist = partner.property_product_pricelist.id
               if False in partner_addr.values():
                   raise osv.except_osv(_('Data Insufficient!'), _('Customer has no addresses defined!'))
               
               vals = self.get_ofert_lines(cr,uid,ids,case,make,partner,partner_addr,pricelist,fpos,lines_to_create,context)
               
               vals['opportunity_id'] = case.id
               
               if partner.id:
                   vals['user_id'] = partner.user_id and partner.user_id.id or uid
               new_id = sale_obj.create(cr, uid, vals, context=context)
               sale_order = sale_obj.browse(cr, uid, new_id, context=context)
               case_obj.write(cr, uid, [case.id], {'ref': 'sale.order,%s' % new_id})
               new_ids.append(new_id)
               message = _("Opportunity  '%s' is converted to Quotation.") % (case.name)
               self.log(cr, uid, case.id, message)
               case_obj.message_append(cr, uid, [case], _("Converted to Sales Quotation(%s).") % (sale_order.name), context=context)
           
           if make.close:
               case_obj.case_close(cr, uid, data)
#           if not new_ids:
#           return {'type': 'ir.actions.act_window_close'}
           if len(new_ids)<=1:
               value = {
                    'name':_("Sale Offer"),
                    'domain': str([('id', 'in', new_ids)]),
                    'view_type': 'form',
                    'view_mode': 'form',
                    'res_model': 'sale.order',
                    'view_id': False,
                    'type': 'ir.actions.act_window',
                    'res_id': new_ids and new_ids[0]
               }
           else:
               value = {
                   'name':_("Sale Offer"),
                   'domain': str([('id', 'in', new_ids)]),
                   'view_type': 'form',
                   'view_mode': 'tree,form',
                   'res_model': 'sale.order',
                   'view_id': False,
                   'type': 'ir.actions.act_window',
                   'res_id': new_ids
               }
           return value

    def _product_ref(self, cr, uid, context=None):
        prod_obj = self.pool.get('product.product')
        
        if context is None:
            context = {}
        
        if context.get('ref'):
            ref = context.get('ref')
            if ("product.product" in ref) or ("product.product" in ref2):
                return True
        if context.get('ref2'):
            ref2 = context.get('ref2')
            if "product.product" in ref2:
                return True
        return False

    _columns = {
        'product_category': fields.many2one('product.category', 'Product Category', help="Select the category of products that will be part of the detail lines of offer"),
        'product_ref': fields.boolean('Product Reference'),
    }
    _defaults = {
        'product_ref': _product_ref,
    }

df_crm_make_sale()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
