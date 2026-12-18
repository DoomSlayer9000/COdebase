from osv import fields, osv
from tools.translate import _
import time
import netsvc
from datetime import datetime,date,timedelta
import df_contract.df_contract
import decimal_precision as dp
from sets import Set

class df_contract_sales(osv.osv):

    _inherit = 'df.contract'    
    
    _columns = {         
        'sale_ids': fields.one2many('sale.order', 'contract_id','Sale Reference'),
       
    }
    
    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              df.contract node'.
        @return: Returns to delete node.
        '''
        sale_order_ids = self.pool.get("sale.order").search(cursor, user, [('contract_id', 'in', ids)])
        
        super(df_contract_sales,self).unlink(cursor, user, ids, context=context)
        
        for sale_order in sale_order_ids:
            #        if purchase_order_id:
            self.pool.get("sale.order").write(cursor, user, sale_order, {'contract_converted':False,'contract_id':None}, context=context)
        
        return True

df_contract_sales()

class df_sale_order(osv.osv):
    _inherit = 'sale.order'
    _description = ''
    
    def action_make_contract(self, cr, uid, ids, context=None):
        obj_sale_order = self.browse(cr, uid, ids[0], context)
    
        order_lines = obj_sale_order.order_line
        if not order_lines:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a sale offer without detail line."))
        if obj_sale_order.contract_id and obj_sale_order.contract_type:
            raise osv.except_osv(_("Error !"), 
                                 _("You cannot create a contract if the offer has a contract document related. First you must delete this reference."))
        else:
            return {
                    'name':_("Create Contract Document"),
                    'view_mode':'form',
                    'view_id':False,
                    'view_type':'form',
                    'res_model':'df.sale.make.contract',
                    'type':'ir.actions.act_window',
#                    'nodestroy': True,
                    'target':'new',
#                        'domain':'[]',
#                        'context': '[]'
            }
            
#    def action_cancel(self, cr, uid, ids, context=None):
#        sale_order_line_obj = self.pool.get('sale.order.line')
#        contract_line_obj = self.pool.get('df.contract.detail_line')
#        
#        if super(df_sale_order, self).action_cancel(cr, uid, ids, context=context):
#            for sale in self.browse(cr, uid, ids, context=context):
#                for line in sale.order_line:
#                    if line.contract_line_id:
#                       sale_order_line_obj.write(cr, uid, line.id, {'contract_line_id': None}, context=context) 
#                if sale.contract_id:
#                    self.write(cr, uid, sale.id, {'contract_id': None}, context=context) 
#        
#        return True
    
    def action_order_create(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
                
        obj_sale_order = self.browse(cr, uid, ids[0], context=context)
        contract_obj = self.pool.get('df.contract').browse(cr, uid, obj_sale_order.contract_id.id, context=context)
        
        if obj_sale_order.contract_id.id==False or obj_sale_order.contract_type==False:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a sale offer without contract reference."))
        
        if obj_sale_order.contract_id.id and not contract_obj.state=='active':
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a sale offer if the contract reference is not in state 'active'."))

        return super(df_sale_order, self).action_order_create(cr, uid, ids, context=context)
    
    def onchange_contract_id(self, cr, uid, ids, contract_id, contract_type, partner_id, pricelist_id, context = None):
        
        contract_obj = self.pool.get('df.contract')
        
        parents = []
        res = {
               'contract_state': False,
               'contract_id': False,
               'contract_type': False,
               }
        
        domain = [('state','=','active'),('sales','=',True),('partner_id','=',partner_id),('pricelist_id','=',pricelist_id),('contract_ids','=',False),('supplement_ids','=',False),('supplement_amount','!=','reduction')]
        if contract_type and not contract_id:
            res['contract_type'] = contract_type
            domain.append(('type','=',contract_type))
        if contract_id:
            ctto = contract_obj.browse(cr, uid, contract_id, context=context)
            domain.append(('type','=',ctto.type))

            res['contract_state'] = ctto.state
            res['contract_type'] = ctto.type
            res['contract_id'] = [ctto.id]

        return {'value': res, 'domain': {'contract_id': domain} }
    
    def onchange_contract_type(self, cr, uid, ids, contract_type, partner_id, pricelist_id, context = None):
        
        res = {'contract_state': False,
               'contract_id': False,
               'contract_type': contract_type,}
        
        parents = contracts = contracts_ids = False
        contract_obj = self.pool.get('df.contract')
        
        domain = [('state','=','active'),('sales','=', True),('partner_id','=',partner_id),('pricelist_id','=',pricelist_id),('contract_ids','=',False),('supplement_ids','=',False),('supplement_amount','!=','reduction')]
        if contract_type:
            domain.append(('type','=',contract_type))
            
        contracts = contract_obj.search(cr, uid, domain, context=context)
        contracts_ids = contracts and contracts[0] or False
        if contracts_ids and contract_type:
#            res['contract_state'] = parents
            res['contract_id'] = contracts_ids
        
        return {'value': res, 'domain': {'contract_id': domain} }
    
    def onchange_price_list(self, cr, uid, ids, pricelist_id, lines_ids, partner_id, current_date, context=None):
        res = {}
        res = super(df_sale_order, self).onchange_price_list(cr, uid, ids, pricelist_id, lines_ids, partner_id, current_date, context=context)
        
        product_pricelist = self.pool.get('product.pricelist')
        pricelist_obj = product_pricelist.browse(cr, uid, pricelist_id, context)
        currency_id = pricelist_obj.currency_id.id
        
        company_id = self.pool.get('res.company')._company_default_get(cr, uid, 'product.template', None)
        company = self.pool.get('res.company').browse(cr, uid, company_id, None)   
        
        if (pricelist_id and currency_id!=company.currency_id.id):
            res['value'].update({
                            'contract_state': False,
                            'contract_id': False,
                            'contract_type': False,
            })
        return res
        
    def order_done(self, cr, uid, ids, context=None):
        
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        
        contract_obj = self.pool.get('df.contract')
        order = self.browse(cr, uid, ids[0], context=context)
        
        if isinstance(ids, (int, long)):
            ids = [ids]
        
        if order.contract_id.id==False or order.contract_type==False:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a sale offer without contract reference."))
            
        if not order.order_line:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot create a sale order without detail lines."))
        
        ctto = contract_obj.browse(cr, uid, order.contract_id.id, context=context)
        if not ctto.lines_ids:
            if ctto.type=='fcontract':
                pass
                
        # obtain the view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_sale_contract', 'view_sale_contract_relation_form')
        value = {}
        # retrieve the associated view
        view_id = False
        if data_id:
            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
        # create the respectie action wizard that must be launched
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id})
            value = {
                    'name':_("Validate detail lines"),
                    'view_mode':'form',
                    'view_type': 'form',
                    'res_model': 'df.sale.make.contract.relation',
                    'view_id': False,
                    'context': context,
                    'views': [(view_id, 'form')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    'nodestroy': True
                    }
        return value
    
    def create_line(self, cr, uid, line, order, context=None):
        data = {}
        
        data = super(df_sale_order, self).create_line(cr, uid, line, order, context=context)
        
        data.update({
            'contract_line_id': line.contract_line_id.id,
         })
        return data
    
    def create_order(self, cr, uid, partner_id, lines_to_create, obj, context=None):
        res = {}
        
        res = super(df_sale_order, self).create_order(cr, uid, partner_id, lines_to_create, obj, context=context)
        
        res.update({
            'contract_type': obj.contract_type, 
            'contract_state': obj.contract_state, 
            'contract_id': obj.contract_id.id
         })
        return res
    
    def _get_contract_state(self, cr, uid, ids, name, arg, context=None):
        res = {}
        contract_obj = self.pool.get('df.contract')
        for sale in self.browse(cr, uid, ids, context=context):
            if sale.contract_id:
                ctto = contract_obj.browse(cr, uid, sale.contract_id.id, context=context)
                res[sale.id] = ctto.state
                continue
            else:
                res[sale.id] = ' '
        return res

    _columns = {
        'contract_type': fields.selection(df_contract.df_contract.AVAILABLE_TYPES, 'Contract Type', help="To filter the type of the associate contract."),
        'contract_state': fields.function(_get_contract_state, string='Contract State', type='char', help="The state of the associate contract."),
        'contract_id': fields.many2one('df.contract', 'Contract Reference', help="Number of contract to associate."),
        'contract_lines':fields.related('contract_id', 'lines_ids', type="one2many", relation="df.contract", string="Contract lines"),
        'contract_converted': fields.boolean('Contract Converted'), 
    }
    
    _defaults = {
#         'contract_type': 'contract',
    }
    
df_sale_order()